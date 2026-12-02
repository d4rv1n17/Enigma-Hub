"""Resolution-independent Enigma identity and cancellable startup motion."""
from functools import lru_cache
from PyQt5.QtCore import Qt, QRectF, QPointF, QElapsedTimer, QTimer, QEvent, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QFontDatabase, QPainter, QPen, QPolygonF, QRadialGradient, QLinearGradient, QPainterPath
from PyQt5.QtWidgets import QWidget, QPushButton, QGridLayout, QGraphicsOpacityEffect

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


@lru_cache(maxsize=12)
def display_font(size):
    # Qt 5 exposes the Windows variable Semibold face as a separate family.
    # Asking the regular family for DemiBold can select/synthesize Bold instead.
    database = QFontDatabase()
    family = next((f for f in database.families() if f.startswith(DISPLAY_FONT) and
                   'Display Semibold' in database.styles(f)), None)
    font = database.font(family, 'Display Semibold', size) if family else QFont('Segoe UI', size, QFont.DemiBold)
    font.setPixelSize(size)
    font.setStyleStrategy(QFont.PreferAntialias)
    return font


def cube(painter, bounds, progress=1.0, material=False):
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
        if material:
            surface = QLinearGradient(10, 8, 80, 92)
            colors = {'#F0EFED': ('#FFFFFF', '#C9C6BE'), '#92908C': ('#B7B3AA', '#65615B'), ACCENT: ('#FFE876', ACCENT)}[color]
            surface.setColorAt(0, QColor(colors[0]))
            surface.setColorAt(1, QColor(colors[1]))
            painter.setBrush(surface)
        else:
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
        painter.setFont(display_font(17))
        painter.setPen(QColor('#F0EFED'))
        painter.drawText(QRectF(47, 0, self.width() - 47, 42), Qt.AlignVCenter | Qt.AlignLeft, 'Enigma Hub')


class StartupIntro(QWidget):
    finished = pyqtSignal()
    duration = 3400

    def __init__(self, language, motion, parent=None):
        super().__init__(parent)
        self.motion_enabled = motion
        self.caption = {'en': 'One hub. More to discover.', 'ru': 'Один хаб. Больше возможностей.',
                        'ro': 'Un hub. Mai multe posibilități.', 'de': 'Ein Hub. Mehr entdecken.',
                        'es': 'Un hub. Más por descubrir.', 'fr': 'Un hub. Plus à découvrir.'}[language]
        self.phase = 0.0 if motion else 1.0
        self.completed = False
        self.setObjectName('startupOverlay')
        self.setAccessibleName('Enigma Hub')
        self.setFocusPolicy(Qt.StrongFocus)
        self.setAttribute(Qt.WA_OpaquePaintEvent)
        self.clock = QElapsedTimer()
        self.timer = QTimer(self)
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.advance)
        self.fade = QGraphicsOpacityEffect(self)
        self.fade.setOpacity(1)
        self.fade.setEnabled(False)
        self.setGraphicsEffect(self.fade)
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
        if self.motion_enabled and elapsed >= self.duration - 400:
            self.fade.setEnabled(True)
            self.fade.setOpacity(max(0, (self.duration - elapsed) / 400))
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

    def focusNextPrevChild(self, next):
        self.skip.setFocus(Qt.TabFocusReason)
        return True

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        center = QPointF(self.width() / 2, self.height() / 2 - 36)
        glow = QRadialGradient(QPointF(center.x(), center.y() - 26), 330)
        glow.setColorAt(0, QColor('#292418'))
        glow.setColorAt(.55, QColor('#191713'))
        glow.setColorAt(1, QColor('#121111'))
        painter.fillRect(self.rect(), glow)
        t = self.phase * self.duration if self.motion_enabled else 2700
        reveal = min(1, max(0, (t - 760) / 620))
        symbol_reveal = min(1, t / 1150)
        painter.save()
        painter.setOpacity(min(1, t / 700) * .6)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor('#4B422D'), 1))
        painter.drawEllipse(QRectF(center.x() - 132, center.y() - 68, 264, 82))
        painter.setPen(QPen(QColor('#2E2A22'), 1))
        painter.drawEllipse(QRectF(center.x() - 165, center.y() - 81, 330, 108))
        painter.restore()
        painter.setPen(Qt.NoPen)
        shadow = QRadialGradient(QPointF(center.x(), center.y() + 40), 92)
        shadow.setColorAt(0, QColor(0, 0, 0, 95))
        shadow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(shadow)
        painter.drawEllipse(QRectF(center.x() - 98, center.y() + 17, 196, 37))
        size = 116 + 12 * (1 - (1 - min(1, t / 1000)) ** 3)
        logo = QRectF(center.x() - size / 2, center.y() - 92, size, size)
        cube(painter, logo, symbol_reveal, material=True)
        sweep = (t - 1250) / 1000
        if 0 < sweep < 1:
            painter.save()
            painter.translate(logo.topLeft())
            painter.scale(size / 96, size / 96)
            clip = QPainterPath()
            for points in (((8,26),(48,4),(88,26),(48,48)), ((8,33),(44,53),(44,91),(8,71)), ((52,53),(88,33),(88,71),(52,91))):
                clip.addPolygon(QPolygonF([QPointF(x,y) for x,y in points]))
                clip.closeSubpath()
            painter.setClipPath(clip)
            x = -45 + sweep * 180
            light = QLinearGradient(x - 25, 0, x + 25, 24)
            light.setColorAt(0, QColor(255,255,255,0))
            light.setColorAt(.5, QColor(255,255,255,65))
            light.setColorAt(1, QColor(255,255,255,0))
            painter.fillRect(QRectF(0,0,96,96), light)
            painter.restore()
        painter.setOpacity(min(1, max(0, (t - 350) / 800)))
        kicker = QFont('Segoe UI Variable Text')
        kicker.setPixelSize(10)
        kicker.setLetterSpacing(QFont.AbsoluteSpacing, 3)
        painter.setFont(kicker)
        painter.setPen(QColor('#A69B80'))
        painter.drawText(QRectF(0,center.y()-148,self.width(),24), Qt.AlignCenter, 'ENIGMA STUDIO')
        painter.setOpacity(reveal)
        painter.setFont(display_font(38))
        painter.setPen(QColor('#F0EFED'))
        painter.drawText(QRectF(0,center.y()+64+10*(1-reveal),self.width(),56), Qt.AlignCenter, 'Enigma Hub')
        painter.setOpacity(min(1, max(0, (t - 1200) / 650)))
        caption = QFont('Segoe UI Variable Text')
        caption.setPixelSize(13)
        painter.setFont(caption)
        painter.setPen(QColor('#A39D99'))
        painter.drawText(QRectF(20,center.y()+121,self.width()-40,26), Qt.AlignCenter, self.caption)
        painter.setOpacity(1)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor('#302D2B'))
        track = QRectF(center.x()-80,center.y()+166,160,2)
        painter.drawRoundedRect(track,1,1)
        painter.setBrush(QColor(ACCENT))
        painter.drawRoundedRect(QRectF(track.x(),track.y(),160*min(1,t/2960),2),1,1)
