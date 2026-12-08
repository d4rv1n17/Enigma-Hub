"""Hub workspace features, kept separate from product installer implementation."""
from datetime import datetime, timezone
import os
from pathlib import Path
from PyQt5.QtCore import Qt, QThread, QTimer, pyqtSignal
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QApplication, QDialog, QFrame, QHBoxLayout, QVBoxLayout, QPushButton, QMenu
import hub_backups
import hub_features
from hub_ecosystem import running_product
from hub_quicklaunch import GlobalShortcut, QuickLaunch, KEYS


class BackupWorker(QThread):
    completed = pyqtSignal(object, str)

    def __init__(self, directory, product, profile, channel, snapshot=None):
        super().__init__()
        self.arguments = directory, product, profile, channel
        self.snapshot = snapshot

    def run(self):
        try:
            if self.snapshot:
                hub_backups.restore(self.snapshot, *self.arguments)
                result = self.snapshot
            else:
                result = hub_backups.create(*self.arguments)
            self.completed.emit(result, '')
        except (OSError, ValueError, KeyError) as error:
            self.completed.emit(None, str(error))


class WorkflowMixin:
    def fc(self, key):
        return hub_features.copy(key, self.state.get('lang', 'en'))

    def init_features(self):
        self.task_queue = list(self.state['download_queue'])
        self.queue_paused = bool(self.task_queue)  # Restored jobs require an explicit resume.
        self.active_queue_job = None
        self.queue_error = ''
        self.restore_product = None
        self.hotkey_error = ''
        self.global_shortcut = GlobalShortcut(self.show_quick_launch)

    def activate_features(self):
        QApplication.instance().aboutToQuit.connect(self.global_shortcut.close)
        if self.state['quick_launch'] and QApplication.platformName() == 'windows':
            self.update_global_shortcut()
        if self.feature_context()['store']:
            self.store_backup_timer = QTimer(self)
            self.store_backup_timer.setInterval(60 * 60 * 1000)
            self.store_backup_timer.timeout.connect(self.daily_store_backups)
            self.store_backup_timer.start()
            QTimer.singleShot(6000, self.daily_store_backups)
        self.update_download_button()

    def update_global_shortcut(self):
        self.global_shortcut.close()
        self.hotkey_error = ''
        if self.state['quick_launch']:
            try:
                self.global_shortcut.register(self.state['quick_key'])
            except (OSError, ValueError):
                self.hotkey_error = self.fc('quick_conflict')
        label = getattr(self, 'hotkey_status', None)
        if label is not None:
            label.setText(self.hotkey_error)
            label.setVisible(bool(self.hotkey_error))
        return not self.hotkey_error

    def set_quick_enabled(self, enabled):
        self.state['quick_launch'] = enabled
        self.update_global_shortcut()
        self.save_state()

    def set_quick_key(self, key):
        self.state['quick_key'] = key
        self.update_global_shortcut()
        self.save_state()

    def show_quick_launch(self):
        previous = getattr(self, 'quick_palette', None)
        if previous is not None:
            previous.hide()
            previous.deleteLater()
        ctx = self.feature_context()
        entries = []
        for product in ctx['products']:
            if self.is_installed(product):
                entries.append(dict(title=product['name'], group='apps', subtitle=self.fc('quick_' + product['id']), icon=QIcon(str(ctx['root'] / 'assets' / (product['id'] + '.png'))),
                                    callback=lambda p=product: self.launch_product(p)))
        for game in ctx['games']:
            if self.find_game_exe(game):
                entries.append(dict(title=game['name'], group='games', icon=ctx['icon']('play'), callback=lambda g=game: self.launch_game(g)))
        def navigate(index):
            self.restore_window()
            self.navigate(index, False)
        entries.extend((dict(title='Enigma Hub', group='commands', subtitle=self.fc('quick_home_note'), icon=self.windowIcon(), callback=self.restore_window),
                        dict(title=ctx['text']('settings'), group='commands', subtitle=self.fc('quick_settings_note'), icon=ctx['icon']('settings'), callback=lambda: navigate(4)),
                        dict(title=ctx['text']('news'), group='commands', subtitle=self.fc('quick_news_note'), icon=ctx['icon']('news'), callback=lambda: navigate(3)),
                        dict(title=self.fc('downloads'), group='commands', subtitle=self.fc('quick_downloads_note'), icon=ctx['icon']('download'), callback=self.show_downloads)))
        self.quick_palette = QuickLaunch(self, self.state['lang'], entries, motion=self.state.get('motion', True), icon=ctx['icon']('search'))
        self.quick_palette.show_centered()

    def backup_context(self, product):
        ctx = self.feature_context()
        channel = None
        identity = 'website'
        if ctx['store']:
            import store_channel
            channel = {key: store_channel.product(key) for key in ('hub', 'cube', 'disk', 'control')}
            identity = channel['hub']['family']
        roots = hub_backups.profiles(os.environ.get('APPDATA', str(ctx['data'].parent)),
                                    os.environ.get('LOCALAPPDATA', str(ctx['data'].parent)), channel)
        data = hub_backups.store_profile(os.environ.get('LOCALAPPDATA', str(ctx['data'].parent)), identity, 'EnigmaHub') if ctx['store'] else ctx['data']
        return data / 'settings-backups', product['id'], roots[product['id']], identity

    def feature_product_locked(self, product):
        return self.restore_product == product['id']

    def backup_settings(self, product, snapshot=None, automatic=False):
        if any(isinstance(worker, BackupWorker) and worker.isRunning() for worker in self.workers):
            return
        ctx = self.feature_context()
        if self.product_busy() or running_product(Path(self.state['paths'][product['id']]) / product['exe']):
            if not automatic:
                self.notify(product['name'], ctx['text']('running') + '\n' + self.fc('backup_confirm'))
            return
        try:
            arguments = self.backup_context(product)
            if automatic:
                latest = hub_backups.snapshots(arguments[0], product['id'], arguments[3])
                if latest and latest[0][1]['created'][:10] == datetime.now(timezone.utc).date().isoformat():
                    return
            if snapshot:
                dialog, content = self.dialog_panel(self.fc('backup_restore'), self.fc('backup_confirm'), 'shield')
                self.dialog_actions(dialog, content, self.fc('backup_restore'), cancel=True)
                if self.present_dialog(dialog) != QDialog.Accepted:
                    return
                self.restore_product = product['id']
            worker = BackupWorker(*arguments, snapshot=snapshot)
            def complete(result, error):
                self.restore_product = None
                if not automatic:
                    self.notify(product['name'], error or (self.fc('backup_restored') if snapshot else self.fc('backup_saved') if result else self.fc('backup_empty')))
            worker.completed.connect(complete)
            def finished():
                if worker in self.workers:
                    self.workers.remove(worker)
                if automatic:
                    QTimer.singleShot(0, lambda: self.daily_store_backups(product['id']))
            worker.finished.connect(finished)
            self.workers.append(worker)
            worker.start()
        except (OSError, ValueError, KeyError) as error:
            self.restore_product = None
            if not automatic:
                self.notify(product['name'], str(error))

    def daily_store_backups(self, after=None):
        if not self.state['backup_auto'] or not self.feature_context()['store'] or self.closing:
            return
        products = self.feature_context()['products']
        start = next((i + 1 for i, p in enumerate(products) if p['id'] == after), 0)
        for product in products[start:]:
            if not self.is_installed(product):
                continue
            try:
                context = self.backup_context(product)
                latest = hub_backups.snapshots(context[0], product['id'], context[3])
                if latest and latest[0][1]['created'][:10] == datetime.now(timezone.utc).date().isoformat():
                    continue
                self.backup_settings(product, automatic=True)
                if any(isinstance(w, BackupWorker) and w.isRunning() for w in self.workers):
                    return
            except (OSError, ValueError):
                continue

    def restore_settings_menu(self, product, button):
        try:
            context = self.backup_context(product)
            saved = hub_backups.snapshots(context[0], product['id'], context[3])
            if not saved:
                self.notify(product['name'], self.fc('backup_empty'))
                return
            menu = QMenu(button)
            for path, metadata in saved:
                label = metadata['created'].replace('T', ' ')[:19] + ' UTC'
                menu.addAction(label, lambda checked=False, file=path: self.backup_settings(product, snapshot=file))
            menu.exec_(button.mapToGlobal(button.rect().bottomLeft()))
        except (OSError, ValueError) as error:
            self.notify(product['name'], str(error))

    def add_backup_controls(self, layout, product):
        row = self.adaptive_row(1160)
        create = QPushButton(self.fc('backup_create'), objectName='secondary')
        create.setIcon(self.feature_context()['icon']('shield'))
        create.clicked.connect(lambda: self.backup_settings(product))
        row.addWidget(create)
        restore = QPushButton(self.fc('backup_restore'), objectName='secondary')
        restore.setIcon(self.feature_context()['icon']('updates'))
        restore.clicked.connect(lambda: self.restore_settings_menu(product, restore))
        row.addWidget(restore)
        layout.addLayout(row)

    def persist_download_queue(self):
        self.state['download_queue'] = ([self.active_queue_job] if self.active_queue_job else []) + list(self.task_queue)
        self.save_state()
        self.update_download_button()

    def update_download_button(self):
        button = getattr(self, 'downloads_button', None)
        if button is not None:
            count = len(self.task_queue) + bool(self.active_queue_job)
            button.setText(str(count))
            button.setToolTip(self.fc('downloads') + ' · ' + str(count))
            button.setAccessibleName(self.fc('downloads') + ' · ' + str(count))
        self.refresh_download_dialog()

    def enqueue_download(self, product, action):
        if self.feature_context()['store']:
            self.show_downloads()
            return
        if action not in ('install', 'update'):
            return
        if any(job['product'] == product['id'] for job in self.task_queue) or (self.active_queue_job and self.active_queue_job['product'] == product['id']):
            self.status_message(product['name'] + ' · ' + self.fc('queued'))
            return
        self.task_queue.append({'product': product['id'], 'action': action})
        self.persist_download_queue()
        self.status_message(product['name'] + ' · ' + self.fc('queued'))

    def start_next_download(self):
        if self.closing or self.queue_paused or self.product_busy() or not self.task_queue:
            return
        job = self.task_queue.pop(0)
        product = next(p for p in self.feature_context()['products'] if p['id'] == job['product'])
        action = 'update' if job['action'] == 'install' and self.is_installed(product) else job['action']
        self.start_task(product, action)
        if not self.active_queue_job:
            self.task_queue.insert(0, job)
            self.queue_paused = True
            self.queue_error = self.fc('queue_error')
        self.persist_download_queue()

    def resume_download_queue(self):
        self.queue_paused = False
        self.queue_error = ''
        self.start_next_download()
        self.update_download_button()

    def pause_download_queue(self):
        self.queue_paused = True
        self.update_download_button()

    def queue_task_finished(self, action, error):
        job = self.active_queue_job
        self.active_queue_job = None
        if error and job:
            self.task_queue = [j for j in self.task_queue if j['product'] != job['product']]
            self.task_queue.insert(0, job)
            self.queue_paused = True
            self.queue_error = self.fc('queue_error')
        self.persist_download_queue()

    def toggle_download_pause(self):
        worker = getattr(self, 'active_product_worker', None)
        if worker and worker.isRunning() and worker.cancellable:
            with worker.download_control.condition:
                if not worker.cancellable:
                    return
                worker.download_control.set_paused(not worker.download_control.paused)
            self.pause_download.setText(self.fc('resume') if worker.download_control.paused else self.fc('pause'))
            if worker.download_control.paused:
                self.transfer_details.setText(self.fc('paused'))
            self.update_download_button()

    def show_downloads(self):
        previous = getattr(self, 'downloads_dialog', None)
        if previous is not None and previous.isVisible():
            previous.raise_()
            previous.activateWindow()
            return
        dialog, layout = self.dialog_panel(self.fc('downloads'), icon='download')
        dialog.resize(690, 580)
        if self.feature_context()['store']:
            import store_channel
            layout.addWidget(self.copy_label(self.fc('downloads_store'), 'subtitle'))
            open_store = QPushButton('Microsoft Store', objectName='primary')
            open_store.clicked.connect(store_channel.open_updates)
            layout.addWidget(open_store)
        else:
            actions = QVBoxLayout()
            add = QPushButton(self.fc('queue_add'), objectName='secondary')
            menu = QMenu(add)
            for product in self.feature_context()['products']:
                action = 'update' if self.is_installed(product) else 'install'
                menu.addAction(product['name'], lambda checked=False, p=product, a=action: self.enqueue_download(p, a))
            add.setMenu(menu)
            actions.addWidget(add)
            start = QPushButton(self.fc('queue_resume'), objectName='primary')
            start.clicked.connect(self.resume_download_queue)
            actions.addWidget(start)
            stop = QPushButton(self.fc('queue_pause'), objectName='secondary')
            stop.clicked.connect(self.pause_download_queue)
            actions.addWidget(stop)
            layout.addLayout(actions)
            self.downloads_status = self.copy_label('', 'body')
            layout.addWidget(self.downloads_status)
            self.downloads_rows = QVBoxLayout()
            host = QFrame()
            host.setLayout(self.downloads_rows)
            layout.addWidget(self.scroll(host), 1)
            self.downloads_signature = None
            self.downloads_dialog = dialog
            self.refresh_download_dialog()
        self.dialog_actions(dialog, layout, 'OK')
        self.present_dialog(dialog)
        if getattr(self, 'downloads_dialog', None) is dialog:
            self.downloads_dialog = None

    def refresh_download_dialog(self):
        if getattr(self, 'downloads_dialog', None) is None:
            return
        worker = getattr(self, 'active_product_worker', None)
        active = self.active_queue_job
        text = self.queue_error or (self.fc('waiting') if self.task_queue else self.fc('queue_empty'))
        if active:
            text = next(p['name'] for p in self.feature_context()['products'] if p['id'] == active['product'])
            text += ' · ' + (self.fc('paused') if worker and worker.download_control.paused else getattr(self, 'transfer_details', None).text() if getattr(self, 'transfer_details', None) else self.fc('waiting'))
        self.downloads_status.setText(text)
        signature = (tuple((j['product'], j['action']) for j in self.task_queue), bool(active), bool(worker and worker.cancellable), bool(worker and worker.download_control.paused))
        if signature == getattr(self, 'downloads_signature', None):
            return
        self.downloads_signature = signature
        while self.downloads_rows.count():
            item = self.downloads_rows.takeAt(0)
            if item.widget():
                item.widget().hide()
                item.widget().deleteLater()
        if worker and worker.cancellable:
            controls = QFrame()
            row = QHBoxLayout(controls)
            pause = QPushButton(self.fc('resume') if worker.download_control.paused else self.fc('pause'), objectName='secondary')
            pause.clicked.connect(self.toggle_download_pause)
            row.addWidget(pause)
            cancel = QPushButton(self.feature_context()['text']('cancel'), objectName='secondary')
            cancel.clicked.connect(self.cancel_product_download)
            row.addWidget(cancel)
            self.downloads_rows.addWidget(controls)
        for index, job in enumerate(self.task_queue):
            product = next(p for p in self.feature_context()['products'] if p['id'] == job['product'])
            card = QFrame(objectName='sectionPanel')
            row = QVBoxLayout(card)
            row.setContentsMargins(12, 10, 12, 10)
            row.addWidget(self.copy_label(str(index + 1) + ' · ' + product['name'] + ' · ' + self.feature_context()['text'](job['action']), 'settingTitle'), 1)
            actions = QHBoxLayout()
            actions.addStretch()
            up = QPushButton('↑', objectName='secondary')
            up.setFixedWidth(44)
            up.setAccessibleName(self.fc('move_up'))
            up.setEnabled(index > 0)
            up.clicked.connect(lambda checked=False, i=index: self.move_queue_job(i))
            actions.addWidget(up)
            remove = QPushButton(self.fc('remove_queue'), objectName='secondary')
            remove.clicked.connect(lambda checked=False, i=index: self.remove_queue_job(i))
            actions.addWidget(remove)
            row.addLayout(actions)
            self.downloads_rows.addWidget(card)
        self.downloads_rows.addStretch()

    def move_queue_job(self, index):
        if 0 < index < len(self.task_queue):
            self.task_queue[index - 1], self.task_queue[index] = self.task_queue[index], self.task_queue[index - 1]
            self.persist_download_queue()

    def remove_queue_job(self, index):
        if 0 <= index < len(self.task_queue):
            self.task_queue.pop(index)
            self.persist_download_queue()
