import ctypes
from ctypes import wintypes
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch
from PyQt5.QtCore import Qt
from PyQt5.QtTest import QTest
import enigma_hub as hub
from test_experience import APP
from hub_quicklaunch import GlobalShortcut
import hub_features


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.patches = [patch.object(hub, 'APPDATA', self.root), patch.object(hub, 'STATE_FILE', self.root / 'settings.json'),
                        patch.object(hub.Hub, 'load_news'), patch.object(hub.Hub, 'check_updates'), patch.object(hub.Hub, 'check_hub_update')]
        for item in self.patches:
            item.start()
        self.window = hub.Hub()

    def tearDown(self):
        self.window.global_shortcut.close()
        self.window.ecosystem_quit = True
        self.window.close()
        self.window.deleteLater()
        APP.processEvents()
        for item in reversed(self.patches):
            item.stop()
        self.temp.cleanup()

    def test_queue_deduplicates_reorders_removes_and_persists(self):
        self.window.enqueue_download(hub.PRODUCTS[0], 'install')
        self.window.enqueue_download(hub.PRODUCTS[0], 'update')
        self.window.enqueue_download(hub.PRODUCTS[1], 'update')
        self.assertEqual(len(self.window.task_queue), 2)
        self.window.move_queue_job(1)
        self.assertEqual(self.window.task_queue[0]['product'], 'disk')
        self.window.remove_queue_job(1)
        saved = self.window.load_state()
        self.assertEqual(saved['download_queue'], [{'product': 'disk', 'action': 'update'}])
        restored = hub.Hub()
        try:
            self.assertTrue(restored.queue_paused)
            self.assertEqual(restored.task_queue, saved['download_queue'])
        finally:
            restored.ecosystem_quit = True
            restored.close()
            restored.deleteLater()

    def test_busy_downloads_are_queued_without_starting_another_worker(self):
        with patch.object(self.window, 'product_busy', return_value=True), patch.object(hub, 'ProductWorker') as worker:
            self.window.start_task(hub.PRODUCTS[0], 'install')
            worker.assert_not_called()
        self.assertEqual(self.window.task_queue[0]['product'], 'cube')

    def test_failed_job_is_retained_and_queue_waits_for_explicit_retry(self):
        self.window.active_queue_job = {'product': 'cube', 'action': 'update'}
        self.window.enqueue_download(hub.PRODUCTS[1], 'install')
        self.window.queue_task_finished('update', 'network failure')
        self.assertTrue(self.window.queue_paused)
        self.assertEqual([j['product'] for j in self.window.task_queue], ['cube', 'disk'])
        with patch.object(self.window, 'start_task') as start:
            self.window.start_next_download()
            start.assert_not_called()
            def started(product, action):
                self.window.active_queue_job = dict(product=product['id'], action=action)
            start.side_effect = started
            self.window.resume_download_queue()
            start.assert_called_once_with(hub.PRODUCTS[0], 'update')
        self.assertEqual(self.window.task_queue, [{'product': 'disk', 'action': 'install'}])

    def test_news_read_state_and_subscriptions_survive_language_changes(self):
        row = dict(name='Enigma Studio', tag='test', source='website', product_id='cube',
                   title='News', body='Story', date='2026-12-07', url='https://enigmastudioo.com/news.html#test',
                   titles={'en': 'News', 'ru': 'Новость'}, bodies={'en': 'Story', 'ru': 'Текст'})
        self.window.news_items = []
        self.window.finish_news_refresh({'Enigma Studio': [row]}, [])
        self.assertEqual(self.window.news_unread_button.count, '1')
        self.window.set_news_subscription('cube', False)
        self.assertEqual(self.window.news_count.text(), '0 / 1')
        self.window.set_news_subscription('cube', True)
        self.window.mark_news_read(row)
        self.window.set_news_unread(True)
        self.assertEqual(self.window.news_count.text(), '0 / 1')
        self.window.filter_news('studio')
        self.window.change_language('ru')
        self.assertTrue(self.window.news_count.text().startswith('0 / '))
        self.assertEqual(len(self.window.state['news_read']), 1)
        self.assertEqual(sum(item.get('source') == 'website' for item in self.window.news_items), 1)

    def test_two_queued_workers_run_sequentially_and_clear_persisted_queue(self):
        import time
        started = []
        class FakeWorker(hub.ProductWorker):
            def run(self):
                started.append(self.product['id'])
                time.sleep(.02)
                self.done.emit('current', '99.0', '', str(self.install_dir))
        with patch.object(hub, 'ProductWorker', FakeWorker), patch.object(hub, 'running_product', return_value=False), patch.object(self.window, 'is_installed', return_value=False):
            self.window.enqueue_download(hub.PRODUCTS[0], 'install')
            self.window.enqueue_download(hub.PRODUCTS[1], 'install')
            self.window.resume_download_queue()
            deadline = time.monotonic() + 4
            while (len(started) < 2 or self.window.product_busy() or self.window.active_queue_job) and time.monotonic() < deadline:
                QTest.qWait(20)
            self.assertEqual(started, ['cube', 'disk'])
            self.assertFalse(self.window.product_busy())
            self.assertEqual(self.window.state['download_queue'], [])

    def test_quick_launch_filters_and_starts_app_without_revealing_hub(self):
        with patch.object(self.window, 'is_installed', return_value=True), patch.object(self.window, 'find_game_exe', return_value=None), patch.object(self.window, 'launch_product') as launch:
            self.window.show_quick_launch()
            palette = self.window.quick_palette
            palette.search.setText('cube')
            APP.processEvents()
            self.assertEqual(palette.results.count(), 1)
            QTest.keyClick(palette.search, Qt.Key_Return)
            APP.processEvents()
            launch.assert_called_once_with(hub.PRODUCTS[0])
            self.assertFalse(self.window.isVisible())
            self.assertFalse(palette.isVisible())

    def test_global_hotkey_is_opt_in_and_conflict_is_reported(self):
        self.assertFalse(self.window.state['quick_launch'])
        with patch.object(self.window.global_shortcut, 'register', side_effect=OSError('occupied')):
            self.window.set_quick_enabled(True)
        self.assertTrue(self.window.hotkey_error)
        self.assertTrue(self.window.hotkey_status.text())
        self.window.set_quick_enabled(False)
        self.assertEqual(self.window.hotkey_error, '')

    def test_palette_sections_empty_search_and_keyboard_work_in_all_languages(self):
        import sys
        errors = []
        with patch.object(sys, 'excepthook', side_effect=lambda *args: errors.append(args)), patch.object(self.window, 'is_installed', return_value=True), patch.object(self.window, 'find_game_exe', return_value=None), patch.object(self.window, 'launch_product') as launch:
            self.window.state['motion'] = False
            for language in hub_features.LANGUAGES:
                self.window.state['lang'] = language
                self.window.show_quick_launch()
                palette = self.window.quick_palette
                palette.resize(640, 720)
                APP.processEvents()
                self.assertEqual(palette.results.count(), 7)
                self.assertEqual(palette.results.item(0).data(Qt.UserRole + 1)['group'], 'apps')
                self.assertEqual(palette.results.item(3).data(Qt.UserRole + 1)['group'], 'commands')
                self.assertEqual(palette.results.horizontalScrollBar().maximum(), 0)
                self.assertEqual(palette.windowOpacity(), 1.0)
                palette.search.setText('no-such-enigma-app')
                APP.processEvents()
                self.assertEqual(palette.results.count(), 0)
                self.assertEqual(palette.pages.currentIndex(), 1)
                QTest.keyClick(palette.search, Qt.Key_Return)
                APP.processEvents()
                launch.assert_not_called()
                palette.search.clear()
                self.assertEqual(palette.pages.currentIndex(), 0)
                QTest.keyClick(palette.search, Qt.Key_Down)
                self.assertEqual(palette.results.currentRow(), 1)
                QTest.keyClick(palette.search, Qt.Key_Escape)
                self.assertFalse(palette.isVisible())
            self.assertEqual(errors, [])

    def test_palette_single_click_launches_once_and_return_from_list_works(self):
        with patch.object(self.window, 'is_installed', return_value=True), patch.object(self.window, 'find_game_exe', return_value=None), patch.object(self.window, 'launch_product') as launch:
            self.window.state['motion'] = False
            self.window.show_quick_launch()
            palette = self.window.quick_palette
            APP.processEvents()
            rect = palette.results.visualItemRect(palette.results.item(1))
            QTest.mouseClick(palette.results.viewport(), Qt.LeftButton, pos=rect.center())
            APP.processEvents()
            launch.assert_called_once_with(hub.PRODUCTS[1])
            self.assertFalse(palette.isVisible())
            launch.reset_mock()
            self.window.show_quick_launch()
            palette = self.window.quick_palette
            palette.results.setCurrentRow(2)
            QTest.keyClick(palette.results, Qt.Key_Return)
            APP.processEvents()
            launch.assert_called_once_with(hub.PRODUCTS[2])

    def test_store_daily_snapshots_are_local_and_not_repeated_the_same_day(self):
        import time
        ctx = self.window.feature_context()
        ctx['store'] = True
        profiles = {}
        for product in hub.PRODUCTS:
            profile = self.root / product['id']
            profile.mkdir()
            name = 'data.json' if product['id'] == 'cube' else 'settings.json'
            value = {'settings': {'language': 'en'}} if product['id'] == 'cube' else {'language': 'en'}
            (profile / name).write_text(json.dumps(value))
            profiles[product['id']] = profile
        with patch.object(self.window, 'feature_context', return_value=ctx), patch.object(self.window, 'is_installed', return_value=True), patch('hub_workflow.running_product', return_value=False), patch.object(self.window, 'backup_context', side_effect=lambda p: (self.root / 'snapshots', p['id'], profiles[p['id']], 'store-test')):
            self.window.daily_store_backups()
            deadline = time.monotonic() + 5
            while (len(list((self.root / 'snapshots').glob('*.json'))) < 3 or self.window.workers) and time.monotonic() < deadline:
                QTest.qWait(20)
            before = sorted(p.name for p in (self.root / 'snapshots').glob('*.json'))
            self.assertEqual(len(before), 3)
            self.window.daily_store_backups()
            QTest.qWait(60)
            self.assertEqual(sorted(p.name for p in (self.root / 'snapshots').glob('*.json')), before)

    def test_store_backup_resolves_both_source_and_hub_destination(self):
        ctx = self.window.feature_context()
        ctx['store'] = True
        families = {key: {'family': 'EnigmaTest.' + key} for key in ('hub','cube','disk','control')}
        physical = self.root / 'physical-hub'
        with patch.object(self.window, 'feature_context', return_value=ctx), patch('store_channel.product', side_effect=lambda key: families[key]), patch('hub_workflow.hub_backups.profiles', return_value={'cube':self.root/'physical-cube'}), patch('hub_workflow.hub_backups.store_profile', return_value=physical) as resolve:
            context = self.window.backup_context(hub.PRODUCTS[0])
        self.assertEqual(context, (physical/'settings-backups','cube',self.root/'physical-cube','EnigmaTest.hub'))
        self.assertEqual(resolve.call_args.args[1:], ('EnigmaTest.hub','EnigmaHub'))

    def test_native_hotkey_message_routes_only_our_id(self):
        callback = Mock()
        shortcut = GlobalShortcut(callback)
        shortcut.registered = True  # Simulated event; no Windows shortcut is registered.
        message = wintypes.MSG()
        message.message = 0x0312
        message.wParam = shortcut.ID + 1
        self.assertEqual(shortcut.nativeEventFilter(b'windows_dispatcher_MSG', ctypes.addressof(message)), (False, 0))
        message.wParam = shortcut.ID
        self.assertEqual(shortcut.nativeEventFilter(b'windows_dispatcher_MSG', ctypes.addressof(message)), (True, 0))
        APP.processEvents()
        callback.assert_called_once()
        shortcut.registered = False

    def test_malformed_feature_state_cannot_inject_queue_jobs(self):
        state = hub_features.sanitize(dict(download_queue=[dict(product='cube', action='delete'), dict(product='../x', action='install'), dict(product='disk', action='update')], news_read=[], quick_launch='yes', news_subscriptions=[{}, 'cube']))
        self.assertEqual(state['download_queue'], [dict(product='disk', action='update')])
        self.assertEqual(state['news_subscriptions'], ['cube'])
        self.assertFalse(state['quick_launch'])
