"""Create a rounded PNG and multi-resolution Windows ICO from a square image."""
import argparse
from pathlib import Path
import struct

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath


def png_bytes(image: QImage) -> bytes:
    data = QByteArray()
    buffer = QBuffer(data)
    buffer.open(QIODevice.OpenModeFlag.WriteOnly)
    if not image.save(buffer, "PNG"):
        raise RuntimeError("PNG encoding failed")
    return bytes(data)


def create_icon(source: Path, output: Path) -> None:
    original = QImage(str(source))
    if original.isNull():
        raise ValueError("无法读取图片")
    width, height = original.width(), original.height()
    # Crop the outer whitespace and strengthen the faint outlines.
    side = int(min(width, height) * .88)
    image = original.copy((width - side) // 2, (height - side) // 2, side, side)
    image = image.scaled(512, 512, Qt.AspectRatioMode.IgnoreAspectRatio,
                         Qt.TransformationMode.SmoothTransformation)
    gray = image.convertToFormat(QImage.Format.Format_Grayscale8)
    table = bytes(max(0, min(247, round(247 - (255 - value) * 1.75))) for value in range(256))
    pixels = bytes(gray.constBits()).translate(table)
    gray = QImage(pixels, gray.width(), gray.height(), gray.bytesPerLine(),
                  QImage.Format.Format_Grayscale8).copy()
    canvas = QImage(512, 512, QImage.Format.Format_ARGB32_Premultiplied)
    canvas.fill(Qt.GlobalColor.transparent)
    painter = QPainter(canvas)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(0, 0, 512, 512), 105, 105)
    painter.setClipPath(clip)
    painter.drawImage(0, 0, gray)
    painter.end()
    output.mkdir(parents=True, exist_ok=True)
    if not canvas.save(str(output / "icon.png"), "PNG"):
        raise RuntimeError("PNG 保存失败")
    sizes = (16, 24, 32, 48, 64, 128, 256)
    images = [png_bytes(canvas.scaled(size, size, Qt.AspectRatioMode.IgnoreAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation)) for size in sizes]
    offset = 6 + 16 * len(sizes)
    entries = []
    for size, data in zip(sizes, images):
        entries.append(struct.pack("<BBBBHHII", size % 256, size % 256, 0, 0, 1, 32, len(data), offset))
        offset += len(data)
    (output / "icon.ico").write_bytes(struct.pack("<HHH", 0, 1, len(sizes)) + b"".join(entries + images))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, default=Path("assets"))
    args = parser.parse_args()
    create_icon(args.source, args.output)
