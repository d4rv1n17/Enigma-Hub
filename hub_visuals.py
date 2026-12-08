"""Resolution-independent Enigma identity and cancellable startup motion."""
from functools import lru_cache
from PyQt5.QtCore import Qt, QRectF, QPointF, QSize, QElapsedTimer, QTimer, QEvent, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QFontDatabase, QFontMetricsF, QImage, QPainter, QPen, QPolygonF, QRadialGradient, QLinearGradient, QPainterPath
from PyQt5.QtWidgets import QWidget, QPushButton, QGridLayout, QGraphicsOpacityEffect, QStyle, QStyleOptionButton

DISPLAY_FONT = 'Segoe UI Variable Display'
ACCENT = '#F4CC0C'


class NewsFilterButton(QPushButton):
    """Stable label and number slots: selection changes color, never geometry."""
    def __init__(self, label, parent=None):
        super().__init__(label, parent)
        self.setObjectName('newsFilter')
        self.setCheckable(True)
        self.setCursor(Qt.PointingHandCursor)
        self.count = '0'
        self.setAccessibleName(label + ': 0')

    def label_font(self):
        font = QFont(self.font())
        font.setPixelSize(12)
        font.setWeight(QFont.DemiBold)
        return font

    def count_width(self):
        return max(26, int(QFontMetricsF(self.label_font()).horizontalAdvance(self.count)) + 10)

    def sizeHint(self):
        width = int(QFontMetricsF(self.label_font()).horizontalAdvance(self.text())) + 1
        return QSize(26 + width + 12 + self.count_width(), 38)

    def minimumSizeHint(self):
        return self.sizeHint()

    def setCount(self, value):
        value = str(value)
        if value != self.count:
            self.count = value
            self.setAccessibleName(self.text() + ': ' + value)
            self.updateGeometry()
            self.update()

    def countRect(self):
        width = self.count_width()
        return QRectF(self.width() - 13 - width, (self.height() - 24) / 2, width, 24)

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        option = QStyleOptionButton()
        self.initStyleOption(option)
        option.text = ''
        self.style().drawControl(QStyle.CE_PushButton, option, painter, self)
        counter = self.countRect()
        painter.setFont(self.label_font())
        painter.setPen(QColor(ACCENT if self.isChecked() else '#C4BEB8'))
        painter.drawText(QRectF(13, 0, counter.left() - 25, self.height()), Qt.AlignVCenter | Qt.AlignLeft, self.text())
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor('#4B3D0D' if self.isChecked() else '#302D28'))
        painter.drawRoundedRect(counter, 5, 5)
        painter.setPen(QColor(ACCENT if self.isChecked() else '#B5AEA8'))
        painter.drawText(counter, Qt.AlignCenter, self.count)


class ProductGrid(QGridLayout):
    """Reflow visible catalog tiles to one, two or three readable columns."""
    def __init__(self, max_columns=3, column_width=300):
        super().__init__()
        self.tiles = []
        self.signature = None
        self.max_columns = max_columns
        self.column_width = column_width
        self.setContentsMargins(0, 0, 0, 0)
        self.setSpacing(14)

    def addWidget(self, widget, *unused):
        self.tiles.append(widget)
        super().addWidget(widget, len(self.tiles) - 1, 0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        visible = [widget for widget in self.tiles if not widget.isHidden()]
        columns = min(self.max_columns, max(1, (width + 14) // (self.column_width + 14)))
        margins = self.contentsMargins()
        cell_width = max(1, (width - margins.left() - margins.right() - (columns - 1) * self.spacing()) // columns)
        total = margins.top() + margins.bottom()
        for start in range(0, len(visible), columns):
            row_height = 0
            for widget in visible[start:start + columns]:
                height = widget.heightForWidth(cell_width) if widget.hasHeightForWidth() else widget.sizeHint().height()
                row_height = max(row_height, height, widget.minimumHeight())
            total += row_height
            if start:
                total += self.spacing()
        return total

    def setGeometry(self, rect):
        visible = tuple(w for w in self.tiles if not w.isHidden())
        columns = min(self.max_columns, max(1, (rect.width() + 14) // (self.column_width + 14)))
        signature = (visible, columns)
        if signature != self.signature:
            self.signature = signature
            while self.count():
                self.takeAt(0)
            for col in range(self.max_columns):
                self.setColumnStretch(col, 1 if col < columns else 0)
            for index, widget in enumerate(visible):
                super().addWidget(widget, index // columns, index % columns)
        super().setGeometry(rect)


@lru_cache(maxsize=12)
def news_image(path):
    return QImage(path)


class NewsArt(QWidget):
    """Website artwork stays centered and complete, including embedded lettering."""
    def __init__(self, path, height=170, parent=None):
        super().__init__(parent)
        self.image = news_image(str(path))
        self.setFixedHeight(height)
        self.setMinimumWidth(0)
        self.setAccessibleName('Enigma Studio')

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHints(QPainter.Antialiasing | QPainter.SmoothPixmapTransform)
        bounds = QRectF(self.rect()).adjusted(.5, .5, -.5, -.5)
        clip = QPainterPath()
        clip.addRoundedRect(bounds, 12, 12)
        painter.setClipPath(clip)
        painter.fillRect(bounds, QColor('#080808'))
        if not self.image.isNull():
            scale = min(bounds.width() / self.image.width(), bounds.height() / self.image.height())
            width, height = self.image.width() * scale, self.image.height() * scale
            target = QRectF(bounds.center().x() - width / 2, bounds.center().y() - height / 2, width, height)
            painter.drawImage(target, self.image)
        painter.setClipping(False)
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QColor('#37332C'))
        painter.drawPath(clip)


@lru_cache(maxsize=12)
def display_font(size):
    # Qt 5 exposes the Windows variable Semibold face as a separate family.
    # Asking the regular family for DemiBold can select/synthesize Bold instead.
    database = QFontDatabase()
    family = next((f for f in database.families() if f.startswith(DISPLAY_FONT) and 'semib' in f.lower()), None)
    font = database.font(family, database.styles(family)[0], size) if family else QFont(DISPLAY_FONT, size, QFont.DemiBold)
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


def product_banner(painter, bounds, logo, product_id, hover=0):
    """One shared art direction, stable logo geometry and native-resolution art."""
    center = bounds.center()
    background = QLinearGradient(bounds.topLeft(), bounds.bottomRight())
    background.setColorAt(0, QColor('#242321'))
    background.setColorAt(1, QColor('#141414'))
    painter.fillRect(bounds, background)
    glow = QRadialGradient(center, bounds.width() * .55)
    glow.setColorAt(0, QColor(244, 204, 12, 15 + int(hover * 9)))
    glow.setColorAt(1, QColor(244, 204, 12, 0))
    painter.fillRect(bounds, glow)
    painter.save()
    painter.translate(center)
    unit = min(bounds.height() / 180, bounds.width() / 260)
    painter.scale(unit, unit)
    painter.setBrush(Qt.NoBrush)
    painter.setPen(QPen(QColor('#39352A'), 1))
    if product_id == 'disk':
        for radius in (72, 100, 128):
            painter.drawEllipse(QRectF(-radius, -radius * .48, radius * 2, radius * .96))
    elif product_id == 'control':
        for x in (-134, -114, -94, 94, 114, 134):
            height = 12 + abs(x % 37)
            painter.drawLine(QPointF(x, -height / 2), QPointF(x, height / 2))
        painter.drawRoundedRect(QRectF(-153, -55, 306, 110), 12, 12)
    else:
        for size in (90, 123, 156):
            painter.drawPolygon(QPolygonF([QPointF(-size, 0), QPointF(0, -size * .48),
                                          QPointF(size, 0), QPointF(0, size * .48)]))
    painter.restore()
    tile_size = min(bounds.height() * .70, bounds.width() * .52, 144)
    tile = QRectF(center.x() - tile_size / 2, center.y() - tile_size / 2, tile_size, tile_size)
    painter.setPen(QPen(QColor('#3D3828'), 1))
    painter.setBrush(QColor('#151515'))
    painter.drawRoundedRect(tile, tile_size * .23, tile_size * .23)
    # Contain, never stretch or crop: all three original logos share a visual slot.
    available = tile_size * .78
    scale = min(available / logo.width(), available / logo.height())
    width, height = logo.width() * scale, logo.height() * scale
    painter.drawPixmap(QRectF(center.x() - width / 2, center.y() - height / 2, width, height), logo, QRectF(logo.rect()))
    painter.setPen(QPen(QColor(244, 204, 12, 80 + int(hover * 95)), 2))
    painter.drawLine(QPointF(center.x() - 13, bounds.bottom() - 11), QPointF(center.x() + 13, bounds.bottom() - 11))


class BrandLockup(QWidget):
    """Control's title-case display typography, painted at the actual screen DPI."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedSize(180, 48)
        self.setAccessibleName('Enigma Hub')

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        cube(painter, QRectF(0, 5, 40, 40))
        painter.setFont(display_font(17))
        painter.setPen(QColor('#F0EFED'))
        ink = QFontMetricsF(painter.font()).tightBoundingRect('Enigma Hub')
        painter.drawText(QPointF(49, self.height() / 2 - ink.center().y()), 'Enigma Hub')


class StartupIntro(QWidget):
    finished = pyqtSignal()
    duration = 3400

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
        self.timer.setTimerType(Qt.PreciseTimer)
        self.timer.timeout.connect(self.advance)
        self.fade = QGraphicsOpacityEffect(self)
        self.fade.setOpacity(1)
        self.fade.setEnabled(False)
        self.setGraphicsEffect(self.fade)
        if parent:
            self.setGeometry(parent.rect())
            parent.installEventFilter(self)

    def eventFilter(self, watched, event):
        if event.type() == QEvent.Resize and watched is self.parent():
            self.setGeometry(watched.rect())
        return super().eventFilter(watched, event)

    def showEvent(self, event):
        super().showEvent(event)
        self.clock.start()
        screen = self.screen()
        refresh = screen.refreshRate() if screen else 60
        self.timer.start(max(4, round(1000 / max(60, refresh))))
        self.setFocus(Qt.OtherFocusReason)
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
        self.setFocus(Qt.TabFocusReason)
        return True

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        center = QPointF(self.width() / 2, self.height() / 2)
        glow = QRadialGradient(QPointF(center.x(), center.y() - 26), 330)
        glow.setColorAt(0, QColor('#292418'))
        glow.setColorAt(.55, QColor('#191713'))
        glow.setColorAt(1, QColor('#121111'))
        painter.fillRect(self.rect(), glow)
        t = self.phase * self.duration if self.motion_enabled else 2700
        symbol_reveal = min(1, t / 1150)
        painter.setPen(Qt.NoPen)
        shadow = QRadialGradient(QPointF(center.x(), center.y() + 40), 92)
        shadow.setColorAt(0, QColor(0, 0, 0, 95))
        shadow.setColorAt(1, QColor(0, 0, 0, 0))
        painter.setBrush(shadow)
        painter.drawEllipse(QRectF(center.x() - 98, center.y() + 17, 196, 37))
        size = 116 + 12 * (1 - (1 - min(1, t / 1000)) ** 3)
        logo = QRectF(center.x() - size / 2, center.y() - size / 2, size, size)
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
