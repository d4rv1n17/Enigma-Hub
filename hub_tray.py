"""A Qt-rendered tray panel with predictable spacing, focus and screen bounds."""
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QColor
from PyQt5.QtWidgets import QApplication, QWidget, QFrame, QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QGraphicsDropShadowEffect
from hub_visuals import BrandLockup

LABELS = {
    'en': ('Open Enigma Hub', 'QUICK LAUNCH', 'Ready in the background', 'No installed apps yet'),
    'ru': ('Открыть Enigma Hub', 'БЫСТРЫЙ ЗАПУСК', 'Работает в фоне', 'Пока нет установленных приложений'),
    'ro': ('Deschide Enigma Hub', 'LANSARE RAPIDĂ', 'Pregătit în fundal', 'Nu există aplicații instalate'),
    'de': ('Enigma Hub öffnen', 'SCHNELLSTART', 'Im Hintergrund bereit', 'Noch keine installierten Apps'),
    'es': ('Abrir Enigma Hub', 'INICIO RÁPIDO', 'Listo en segundo plano', 'No hay aplicaciones instaladas'),
    'fr': ('Ouvrir Enigma Hub', 'LANCEMENT RAPIDE', 'Prêt en arrière-plan', 'Aucune application installée'),
}

STYLE = '''
QWidget#trayPopup { background: transparent; }
QFrame#traySurface { background: #191817; border: 1px solid #4A4337; border-radius: 14px; }
QLabel { color: #C4BEB8; background: transparent; border: none; font-family: 'Segoe UI Variable Text', 'Segoe UI'; }
QLabel#trayStatus { color: #A39D99; font-size: 12px; }
QLabel#trayVersion { color: #817A74; font-size: 11px; }
QLabel#traySection { color: #BDAA66; font-size: 10px; font-weight: 600; padding: 7px 10px 4px; }
QFrame#trayDivider { background: #38332C; border: none; min-height: 1px; max-height: 1px; margin: 5px 4px; }
QPushButton#trayAction { background: transparent; color: #E0DBD5; border: 1px solid transparent; border-radius: 8px; padding: 9px 10px; text-align: left; font-family: 'Segoe UI Variable Text', 'Segoe UI'; font-size: 13px; font-weight: 500; qproperty-iconSize: 20px 20px; }
QPushButton#trayAction:hover { background: #2C2922; border-color: #494132; }
QPushButton#trayAction:focus { background: #352C07; border-color: #8A7430; color: #F4CC0C; }
QPushButton#trayAction:pressed { background: #40360F; }
QPushButton#trayAction:disabled { color: #817A74; background: transparent; border-color: transparent; }
'''


class TrayPopup(QWidget):
    def __init__(self, parent, version, language, status):
        super().__init__(parent, Qt.Popup | Qt.FramelessWindowHint)
        self.setWindowTitle('Enigma Hub — tray')
        self.setObjectName('trayPopup')
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setStyleSheet(STYLE)
        self.setFixedWidth(332)
        self.buttons = []
        self.product_buttons = {}
        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 10, 10, 14)
        surface = QFrame(objectName='traySurface')
        shadow = QGraphicsDropShadowEffect(surface)
        shadow.setBlurRadius(20)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(0, 0, 0, 150))
        surface.setGraphicsEffect(shadow)
        outer.addWidget(surface)
        self.content = QVBoxLayout(surface)
        self.content.setContentsMargins(12, 10, 12, 12)
        self.content.setSpacing(3)
        header = QHBoxLayout()
        header.setContentsMargins(5, 0, 5, 0)
        header.addWidget(BrandLockup())
        header.addStretch()
        header.addWidget(QLabel(version, objectName='trayVersion'), 0, Qt.AlignVCenter)
        self.content.addLayout(header)
        note = QLabel(status or LABELS[language][2], objectName='trayStatus')
        note.setWordWrap(True)
        note.setContentsMargins(10, 0, 8, 9)
        self.content.addWidget(note)

    def section(self, label):
        self.content.addWidget(QLabel(label, objectName='traySection'))

    def divider(self):
        self.content.addWidget(QFrame(objectName='trayDivider'))

    def add_action(self, text, icon, callback, enabled=True, key=None):
        button = QPushButton(text, objectName='trayAction')
        button.setIcon(icon)
        button.setIconSize(QSize(20, 20))
        button.setEnabled(enabled)
        button.setCursor(Qt.PointingHandCursor)
        button.setFocusPolicy(Qt.StrongFocus)
        button.setAccessibleName(text)
        def trigger():
            self.hide()
            callback()
        button.clicked.connect(trigger)
        self.content.addWidget(button)
        self.buttons.append(button)
        if key:
            self.product_buttons[key] = button
        return button

    def show_at(self, point):
        self.adjustSize()
        screen = QApplication.screenAt(point) or QApplication.primaryScreen()
        area = screen.availableGeometry()
        x = point.x() - self.width() + 20
        y = point.y() - self.height() - 6 if point.y() > area.center().y() else point.y() + 6
        x = max(area.left(), min(x, area.right() - self.width() + 1))
        y = max(area.top(), min(y, area.bottom() - self.height() + 1))
        self.move(x, y)
        self.show()
        self.raise_()
        self.activateWindow()
        first = next((button for button in self.buttons if button.isEnabled()), None)
        if first:
            first.setFocus(Qt.PopupFocusReason)

    def focusNextPrevChild(self, next):
        available = [button for button in self.buttons if button.isEnabled()]
        if not available:
            return False
        current = self.focusWidget()
        index = available.index(current) if current in available else (-1 if next else 0)
        available[(index + (1 if next else -1)) % len(available)].setFocus(Qt.TabFocusReason)
        return True

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.hide()
        elif event.key() in (Qt.Key_Down, Qt.Key_Up):
            self.focusNextPrevChild(event.key() == Qt.Key_Down)
        elif event.key() in (Qt.Key_Return, Qt.Key_Enter):
            focused = self.focusWidget()
            if focused in self.buttons and focused.isEnabled():
                focused.click()
        else:
            super().keyPressEvent(event)
