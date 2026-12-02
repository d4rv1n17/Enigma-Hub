"""Resolution-independent Enigma identity and cancellable startup motion."""
from PyQt5.QtCore import Qt, QRectF, QPointF, QElapsedTimer, QTimer, QEvent, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QPainter, QPen, QPolygonF, QRadialGradient
from PyQt5.QtWidgets import QWidget, QPushButton, QGridLayout

DISPLAY_FONT = 'Segoe UI Variable Display'
ACCENT = '#F4CC0C'


class ProductGrid(QGridLayout):
    """Reflow visible catalog tiles to one, two or three readable columns."""
    def __init__(self):
        super().__init__()
        self.tiles = []
        self.signature = None
        self.setContentsMargins(0, 0, 0, 0)
        self.setSpacing(14)

    def addWidget(self, widget, *unused):
        self.tiles.append(widget)
        super().addWidget(widget, len(self.tiles) - 1, 0)

    def setGeometry(self, rect):
        visible = tuple(w for w in self.tiles if not w.isHidden())
        columns = min(3, max(1, (rect.width() + 14) // 314))
        signature = (visible, columns)
        if signature != self.signature:
            self.signature = signature
            while self.count():
                self.takeAt(0)
            for col in range(3):
                self.setColumnStretch(col, 1 if col < columns else 0)
            for index, widget in enumerate(visible):
                super().addWidget(widget, index // columns, index % columns)
        super().setGeometry(rect)


def display_font(size, weight=QFont.DemiBold):
    font = QFont(DISPLAY_FONT, size, weight)
    font.setStyleStrategy(QFont.PreferAntialias)
    return font


def cube(painter, bounds, progress=1.0):
    """Three independently assembling faces; shared with the static wordmark."""
    faces = (
        ('#F0EFED', [(8, 26), (48, 4), (88, 26), (48, 48)], (0, -20), 0.0),
        ('#92908C', [(8, 33), (44, 53), (44, 91), (8, 71)], (-20, 12), .12),
        (ACCENT, [(52, 53), (88, 33), (88, 71), (52, 91)], (20, 12), .25),
    )
    painter.save()
    painter.translate(bounds.topLeft())
    painter.scale(bounds.width() / 96, bounds.height() / 96)
    painter.setPen(Qt.NoPen)
    for color, points, offset, delay in faces:
        amount = min(1, max(0, (progress - delay) / .65))
        eased = 1 - (1 - amount) ** 3
        painter.save()
        painter.setOpacity(painter.opacity() * amount)
        painter.translate(offset[0] * (1 - eased), offset[1] * (1 - eased))
        painter.setBrush(QColor(color))
        painter.drawPolygon(QPolygonF([QPointF(x, y) for x, y in points]))
        painter.restore()
    painter.restore()


class BrandLockup(QWidget):
    """Control's title-case display typography, painted at the actual screen DPI."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(180, 42)
        self.setAccessibleName('Enigma Hub')

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        cube(painter, QRectF(0, 2, 36, 36))
        painter.setFont(display_font(14))
        painter.setPen(QColor('#F0EFED'))
        painter.drawText(QRectF(47, 0, self.width() - 47, 42), Qt.AlignVCenter | Qt.AlignLeft, 'Enigma Hub')


class StartupIntro(QWidget):
    finished = pyqtSignal()
    duration = 3020

    def __init__(self, language, motion, parent=None):
        super().__init__(parent)
        self.motion_enabled = motion
        self.phase = 0.0 if motion else 1.0
        self.completed = False
        self.setObjectName('startupOverlay')
        self.setAccessibleName('Enigma Hub')
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self.clock = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.advance)
        labels = {'en': 'Skip intro', 'ru': 'Пропустить', 'ro': 'Omite', 'de': 'Überspringen', 'es': 'Omitir', 'fr': 'Passer'}
        self.skip = QPushButton(labels[language] + '  ·  Esc', self, objectName='introSkip')
        self.skip.setCursor(Qt.PointingHandCursor)
        self.skip.clicked.connect(self.finish)
        self.setStyleSheet('QPushButton#introSkip { color:#A39D99; background:transparent; border:1px solid #302D2B; border-radius:8px; padding:8px 14px; } QPushButton#introSkip:hover, QPushButton#introSkip:focus { color:#F0EFED; border-color:#F4CC0C; }')
        if parent:
            self.setGeometry(parent.rect())
            parent.installEventFilter(self)

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Resize and watched is self.parent():
            self.setGeometry(watched.rect())
        return super().eventFilter(watched, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.skip.adjustSize()
        self.skip.move(self.width() - self.skip.width() - 28, self.height() - self.skip.height() - 28)

    def showEvent(self, event):
        super().showEvent(event)
        self.clock.start()
        screen = self.screen()
        refresh = screen.refreshRate() if screen else 60
        self.timer.start(max(4, round(1000 / max(60, refresh))))
        self.skip.setFocus(Qt.OtherFocusReason)
        self.raise_()

    def advance(self):
        elapsed = self.clock.elapsed()
        self.phase = min(1, elapsed / self.duration) if self.motion_enabled else 1
        self.update()
        if elapsed >= (self.duration if self.motion_enabled else 350):
            self.finish()

    def finish(self):
        if self.completed:
            return
        self.completed = True
        self.timer.stop()
        self.hide()
        self.finished.emit()
        self.deleteLater()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.finish()
        else:
            super().keyPressEvent(event)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor('#121111'))
        center = QPointF(self.width() / 2, self.height() / 2 - 20)
        glow = QRadialGradient(center, 270)
        glow.setColorAt(0, QColor('#252116'))
        glow.setColorAt(1, QColor('#121111'))
        painter.fillRect(self.rect(), glow)
        t = self.phase * self.duration if self.motion_enabled else 2400
        exit_opacity = min(1, max(0, (self.duration - t) / 320)) if self.motion_enabled else 1
        painter.setOpacity(exit_opacity)
        size = 100 + 12 * min(1, t / 880)
        cube(painter, QRectF(center.x() - size / 2, center.y() - 100, size, size), min(1, t / 1050))
        ring = min(1, max(0, (t - 850) / 780))
        painter.save()
        painter.setOpacity(exit_opacity * .35 * (1 - ring))
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor(ACCENT), 1))
        r = 70 + ring * 28
        painter.drawRoundedRect(QRectF(center.x() - r, center.y() - 44 - r, r * 2, r * 2), 30, 30)
        painter.restore()
        reveal = min(1, max(0, (t - 700) / 580))
        painter.setOpacity(reveal * exit_opacity)
        painter.setFont(display_font(25))
        painter.setPen(QColor('#F0EFED'))
        painter.drawText(QRectF(0, center.y() + 37 + 9 * (1 - reveal), self.width(), 48), Qt.AlignCenter, 'Enigma Hub')
        painter.setFont(QFont('Segoe UI Variable Text', 10))
        painter.setPen(QColor('#A39D99'))
        painter.drawText(QRectF(0, center.y() + 88, self.width(), 26), Qt.AlignCenter, 'ENIGMA STUDIO')
        painter.setOpacity(exit_opacity)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor('#302D2B'))
        track = QRectF(center.x() - 70, center.y() + 139, 140, 2)
        painter.drawRoundedRect(track, 1, 1)
        painter.setBrush(QColor(ACCENT))
        painter.drawRoundedRect(QRectF(track.x(), track.y(), 140 * min(1, t / 2660), 2), 1, 1)
