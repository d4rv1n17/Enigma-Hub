"""Compile the existing vector identity at each Windows icon size, without rescaling."""
from pathlib import Path
import struct
from PyQt5.QtCore import QBuffer, QIODevice, QRectF, Qt
from PyQt5.QtGui import QGuiApplication, QImage, QPainter
from PyQt5.QtSvg import QSvgRenderer

root = Path(__file__).resolve().parents[1]
app = QGuiApplication.instance() or QGuiApplication([])
renderer = QSvgRenderer(str(root / 'assets' / 'hub-symbol.svg'))
if not renderer.isValid():
    raise ValueError('Invalid Hub vector identity')
frames = []
for size in (16, 20, 24, 32, 40, 48, 64, 128, 256):
    picture = QImage(size, size, QImage.Format_ARGB32_Premultiplied)
    picture.fill(Qt.transparent)
    painter = QPainter(picture)
    painter.setRenderHint(QPainter.Antialiasing)
    renderer.render(painter, QRectF(0, 0, size, size))
    painter.end()
    buffer = QBuffer()
    buffer.open(QIODevice.WriteOnly)
    if not picture.save(buffer, 'PNG'):
        raise OSError('Cannot encode icon frame')
    frames.append((size, bytes(buffer.data())))
offset = 6 + 16 * len(frames)
directory, pixels = [], []
for size, data in frames:
    directory.append(struct.pack('<BBBBHHII', size % 256, size % 256, 0, 0, 1, 32, len(data), offset))
    pixels.append(data)
    offset += len(data)
(root / 'assets' / 'hub-icon.ico').write_bytes(struct.pack('<HHH', 0, 1, len(frames)) + b''.join(directory + pixels))
print('Built Hub ICO with 9 native vector-rendered sizes')
