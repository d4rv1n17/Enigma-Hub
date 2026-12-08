"""Optional Windows registered hotkey and an accessible local command palette."""
import ctypes
from ctypes import wintypes
import sys
from PyQt5.QtCore import Qt, QSize, QRectF, QAbstractNativeEventFilter, QTimer, QEvent, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QIcon, QPainter, QColor, QFont, QFontMetricsF, QLinearGradient, QPen
from PyQt5.QtWidgets import QApplication, QDialog, QVBoxLayout, QHBoxLayout, QFrame, QLineEdit, QListWidget, QListWidgetItem, QLabel, QPushButton, QStackedWidget, QStyledItemDelegate, QStyle, QAbstractItemView
from hub_features import copy

KEYS = {'ctrl_alt_space': ('Ctrl + Alt + Space', 0x0002 | 0x0001 | 0x4000, 0x20),
        'ctrl_shift_space': ('Ctrl + Shift + Space', 0x0002 | 0x0004 | 0x4000, 0x20),
        'ctrl_alt_k': ('Ctrl + Alt + K', 0x0002 | 0x0001 | 0x4000, ord('K'))}


class GlobalShortcut(QAbstractNativeEventFilter):
    ID = 0x45A1

    def __init__(self, callback):
        super().__init__()
        self.callback, self.registered = callback, False

    def register(self, key):
        self.close()
        if sys.platform != 'win32':
            raise OSError('Global shortcuts are supported on Windows')
        _, modifiers, code = KEYS[key]
        if not ctypes.windll.user32.RegisterHotKey(None, self.ID, modifiers, code):
            raise OSError('The shortcut is already in use or unavailable')
        QApplication.instance().installNativeEventFilter(self)
        self.registered = True

    def close(self):
        if self.registered:
            QApplication.instance().removeNativeEventFilter(self)
            ctypes.windll.user32.UnregisterHotKey(None, self.ID)
            self.registered = False

    def nativeEventFilter(self, event_type, message):
        if self.registered and bytes(event_type) in (b'windows_generic_MSG', b'windows_dispatcher_MSG'):
            msg = wintypes.MSG.from_address(int(message))
            if msg.message == 0x0312 and msg.wParam == self.ID:
                QTimer.singleShot(0, self.callback)
                return True, 0
        return False, 0


class LaunchDelegate(QStyledItemDelegate):
    """Vector row chrome; text metrics reserve space for every trailing action."""
    ROLE = Qt.UserRole + 1

    def __init__(self, parent, language):
        super().__init__(parent)
        self.language = language

    def sizeHint(self, option, index):
        row = index.data(self.ROLE)
        return QSize(260, 66 + (27 if row.get('heading') else 0))

    def paint(self, painter, option, index):
        painter.save()
        painter.setRenderHints(QPainter.Antialiasing | QPainter.TextAntialiasing | QPainter.SmoothPixmapTransform)
        data = index.data(self.ROLE)
        rect = QRectF(option.rect).adjusted(0, 0, -1, 0)
        def font(size, bold=False):
            result = QFont('Segoe UI Variable Text')
            result.setPixelSize(size)
            result.setWeight(QFont.DemiBold if bold else QFont.Normal)
            return result
        if data.get('heading'):
            painter.setFont(font(10, True))
            painter.setPen(QColor('#A9A198'))
            painter.drawText(rect.adjusted(10, 0, -10, 0), Qt.AlignTop | Qt.AlignLeft, data['heading'].upper())
            rect.adjust(0, 27, 0, 0)
        rect.adjust(0, 1, 0, -3)
        selected = bool(option.state & QStyle.State_Selected)
        hovered = bool(option.state & QStyle.State_MouseOver)
        if selected:
            gradient = QLinearGradient(rect.topLeft(), rect.topRight())
            gradient.setColorAt(0, QColor('#37301A'))
            gradient.setColorAt(1, QColor('#27251F'))
            painter.setBrush(gradient)
            painter.setPen(QPen(QColor('#6B5A2A'), 1))
        else:
            painter.setBrush(QColor('#242321' if hovered else '#1B1A18'))
            painter.setPen(QPen(QColor('#35312A' if hovered else '#25231F'), 1))
        painter.drawRoundedRect(rect.adjusted(.5, .5, -.5, -.5), 10, 10)
        if selected:
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor('#F4CC0C'))
            painter.drawRoundedRect(QRectF(rect.left() + 1, rect.top() + 17, 3, rect.height() - 34), 1.5, 1.5)
        icon_box = QRectF(rect.left() + 12, rect.top() + 10, 40, 40)
        painter.setPen(QPen(QColor('#403A2C' if selected else '#302D28'), 1))
        painter.setBrush(QColor('#141412'))
        painter.drawRoundedRect(icon_box, 9, 9)
        icon = index.data(Qt.DecorationRole)
        if isinstance(icon, QIcon):
            icon.paint(painter, icon_box.adjusted(5, 5, -5, -5).toRect())
        action = copy('quick_open', self.language) if data['group'] == 'commands' else data['action']
        painter.setFont(font(11, selected))
        action_width = max(66, QFontMetricsF(painter.font()).horizontalAdvance(action) + 22)
        pill = QRectF(rect.right() - action_width - 13, rect.center().y() - 13, action_width, 26)
        painter.setPen(QColor('#F4CC0C' if selected else '#979187'))
        painter.drawText(pill, Qt.AlignCenter, action)
        left, right = icon_box.right() + 12, pill.left() - 12
        title_rect = QRectF(left, rect.top() + (9 if data.get('subtitle') else 19), max(0, right-left), 23)
        painter.setFont(font(14, True))
        painter.setPen(QColor('#FFF4D1' if selected else '#F1EEEA'))
        title = QFontMetricsF(painter.font()).elidedText(index.data(Qt.DisplayRole), Qt.ElideRight, int(title_rect.width()))
        painter.drawText(title_rect, Qt.AlignVCenter | Qt.AlignLeft, title)
        if data.get('subtitle'):
            painter.setFont(font(11))
            painter.setPen(QColor('#B9AD91' if selected else '#918B83'))
            subtitle = QFontMetricsF(painter.font()).elidedText(data['subtitle'], Qt.ElideRight, int(title_rect.width()))
            painter.drawText(QRectF(left, rect.top()+33, title_rect.width(), 19), Qt.AlignVCenter | Qt.AlignLeft, subtitle)
        painter.restore()


class QuickLaunch(QDialog):
    def __init__(self, parent, language, entries, motion=True, icon=None):
        super().__init__(parent, Qt.Popup | Qt.FramelessWindowHint)
        self.language = language
        self.motion_enabled = motion
        self.setWindowTitle('Enigma Hub — ' + copy('quick_launch', language))
        self.setObjectName('quickLaunch')
        self.entries = entries
        self.results = None
        self.setStyleSheet('''QDialog#quickLaunch { background:#171614; border:1px solid #5A4E32; border-radius:16px; }
QLabel { background:transparent; border:none; color:#A69D91; font-family:"Segoe UI Variable Text"; font-size:11px; }
QLabel#quickTitle { color:#F5F1E9; font-size:21px; font-weight:600; }
QLabel#quickEyebrow { color:#F4CC0C; font-size:10px; font-weight:600; }
QLabel#quickEmptyTitle { color:#EBE6DC; font-size:17px; font-weight:600; }
QFrame#quickSearchBox { background:#23211D; border:1px solid #52482E; border-radius:10px; }
QLineEdit#quickSearch { background:transparent; color:#F4F0E8; border:none; padding:10px 0; font-size:14px; selection-background-color:#665314; }
QPushButton#quickDismiss { background:#25221C; color:#BDB2A0; border:1px solid #443C2D; border-radius:6px; padding:5px 9px; font-size:11px; }
QPushButton#quickDismiss:hover { background:#393121; color:#F4CC0C; }
QPushButton#quickDismiss:focus { border-color:#F4CC0C; }
QListWidget#quickResults { background:transparent; border:none; outline:none; padding:0; }
QListWidget#quickResults::item { background:transparent; border:none; padding:0; }
QScrollBar:vertical { background:transparent; width:5px; margin:0; }
QScrollBar::handle:vertical { background:#514B3E; border-radius:2px; min-height:26px; }
QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical { height:0; }
QScrollBar::add-page:vertical,QScrollBar::sub-page:vertical { background:transparent; }
QFrame#quickDivider { background:#363127; border:none; max-height:1px; }
QLabel#quickKey { color:#DBD1BE; background:#28241C; border:1px solid #443B2C; border-radius:4px; padding:3px 5px; font-size:10px; }''')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 14)
        layout.setSpacing(12)
        heading = QHBoxLayout()
        titles = QVBoxLayout()
        titles.setSpacing(4)
        titles.addWidget(QLabel('ENIGMA HUB', objectName='quickEyebrow'))
        titles.addWidget(QLabel(copy('quick_launch', language), objectName='quickTitle'))
        heading.addLayout(titles, 1)
        dismiss = QPushButton('Esc', objectName='quickDismiss')
        dismiss.setAccessibleName(copy('quick_close', language))
        dismiss.clicked.connect(self.reject)
        heading.addWidget(dismiss, 0, Qt.AlignTop)
        layout.addLayout(heading)
        caption = QLabel(copy('quick_caption', language))
        caption.setWordWrap(True)
        layout.addWidget(caption)
        search_box = QFrame(objectName='quickSearchBox')
        search_layout = QHBoxLayout(search_box)
        search_layout.setContentsMargins(14, 0, 12, 0)
        search_layout.setSpacing(12)
        if icon is not None:
            search_icon = QLabel()
            search_icon.setPixmap(icon.pixmap(20, 20))
            search_layout.addWidget(search_icon)
        self.search = QLineEdit(objectName='quickSearch')
        self.search.setClearButtonEnabled(True)
        self.search.setPlaceholderText(copy('quick_search', language))
        self.search.setAccessibleName(copy('quick_search', language))
        self.search.installEventFilter(self)
        search_layout.addWidget(self.search, 1)
        layout.addWidget(search_box)
        self.pages = QStackedWidget()
        self.results = QListWidget(objectName='quickResults')
        self.results.setItemDelegate(LaunchDelegate(self.results, language))
        self.results.setMouseTracking(True)
        self.results.setSpacing(1)
        self.results.setVerticalScrollMode(QAbstractItemView.ScrollPerPixel)
        self.results.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.results.setIconSize(QSize(24, 24))
        self.results.setAccessibleName(copy('quick_launch', language))
        self.pages.addWidget(self.results)
        empty = QFrame()
        empty_layout = QVBoxLayout(empty)
        empty_layout.addStretch()
        if icon is not None:
            empty_icon = QLabel()
            empty_icon.setPixmap(icon.pixmap(32, 32))
            empty_layout.addWidget(empty_icon, 0, Qt.AlignHCenter)
        for key, name in (('quick_empty', 'quickEmptyTitle'), ('quick_empty_note', 'quickEmptyNote')):
            label = QLabel(copy(key, language), objectName=name)
            label.setAlignment(Qt.AlignCenter)
            label.setWordWrap(True)
            empty_layout.addWidget(label)
        empty_layout.addStretch()
        self.pages.addWidget(empty)
        layout.addWidget(self.pages, 1)
        divider = QFrame(objectName='quickDivider')
        divider.setFixedHeight(1)
        layout.addWidget(divider)
        footer = QHBoxLayout()
        footer.setSpacing(6)
        for keys, label in (('↑ ↓', 'quick_navigate'), ('Enter', 'quick_open')):
            footer.addWidget(QLabel(keys, objectName='quickKey'))
            footer.addWidget(QLabel(copy(label, language)))
            footer.addSpacing(6)
        footer.addStretch()
        self.result_count = QLabel()
        footer.addWidget(self.result_count)
        layout.addLayout(footer)
        self.fade = QPropertyAnimation(self, b'windowOpacity', self)
        self.fade.setDuration(140)
        self.fade.setEasingCurve(QEasingCurve.OutCubic)
        self.search.textChanged.connect(self.filter)
        self.search.returnPressed.connect(self.activate_current)
        self.results.itemClicked.connect(lambda item: self.activate_current())
        self.results.installEventFilter(self)
        self.filter('')

    def filter(self, query):
        selected = self.results.currentItem().data(Qt.UserRole) if self.results.currentItem() else None
        self.results.clear()
        terms = query.casefold().split()
        visible = [(i, e) for i, e in enumerate(self.entries) if all(term in (e['title'] + ' ' + e.get('keywords', '') + ' ' + e.get('subtitle', '')).casefold() for term in terms)]
        previous_group = None
        for index, entry in visible:
            group = entry.get('group', 'apps')
            heading = copy('quick_' + group, self.language) + '  ·  ' + str(sum(e.get('group', 'apps') == group for _, e in visible)) if group != previous_group else ''
            previous_group = group
            item = QListWidgetItem(entry.get('icon', QIcon()), entry['title'])
            item.setData(Qt.UserRole, index)
            item.setData(LaunchDelegate.ROLE, dict(group=group, subtitle=entry.get('subtitle', ''), heading=heading, action={'en':'Launch','ru':'Запустить','ro':'Lansează','de':'Starten','es':'Iniciar','fr':'Lancer'}.get(self.language, 'Launch')))
            item.setToolTip(entry['title'] + ('\n' + entry['subtitle'] if entry.get('subtitle') else ''))
            item.setData(Qt.AccessibleDescriptionRole, entry.get('subtitle', ''))
            self.results.addItem(item)
            if index == selected:
                self.results.setCurrentItem(item)
        if not self.results.currentItem() and self.results.count():
            self.results.setCurrentRow(0)
        self.pages.setCurrentIndex(0 if visible else 1)
        self.result_count.setText(copy('quick_matches', self.language) + ' · ' + str(len(visible)))
        if self.results.currentItem():
            self.results.scrollToItem(self.results.currentItem())
        if self.isVisible():
            area = QApplication.primaryScreen().availableGeometry()
            self.resize(self.width(), min(self.content_height(), area.bottom() - self.y() - 12))

    def content_height(self):
        rows = sum(self.results.sizeHintForRow(i) + 2 for i in range(self.results.count()))
        return min(790, max(170, rows) + 250)

    def activate_current(self):
        current = self.results.currentItem()
        if current is None:
            return
        callback = self.entries[current.data(Qt.UserRole)]['callback']
        self.hide()
        QTimer.singleShot(0, callback)

    def eventFilter(self, watched, event):
        if watched is self.results and event.type() == QEvent.KeyPress and event.key() in (Qt.Key_Return, Qt.Key_Enter):
            self.activate_current()
            return True
        if watched is self.search and event.type() == QEvent.KeyPress:
            if event.key() in (Qt.Key_Up, Qt.Key_Down) and self.results.count():
                direction = 1 if event.key() == Qt.Key_Down else -1
                self.results.setCurrentRow((self.results.currentRow() + direction) % self.results.count())
                return True
        return super().eventFilter(watched, event)

    def show_centered(self):
        # Explicitly use the primary screen; opening the palette must not cover
        # a film on another monitor merely because the pointer was there.
        area = QApplication.primaryScreen().availableGeometry()
        self.resize(min(640, area.width() - 32), min(self.content_height(), area.height() - 40))
        self.move(area.center().x() - self.width() // 2, area.top() + max(20, (area.height() - self.height()) // 3))
        self.show()
        self.raise_()
        self.activateWindow()
        self.search.setFocus()

    def showEvent(self, event):
        super().showEvent(event)
        self.fade.stop()
        if self.motion_enabled:
            self.fade.setStartValue(.86)
            self.fade.setEndValue(1.0)
            self.fade.start()
        else:
            self.setWindowOpacity(1.0)

    def hideEvent(self, event):
        self.fade.stop()
        self.setWindowOpacity(1.0)
        super().hideEvent(event)
