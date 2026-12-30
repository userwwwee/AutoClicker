"""Pastel Qt styling and an original, resolution-independent cat illustration."""
from math import cos, pi, sin

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QLinearGradient, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from . import resources_rc  # Register embedded Qt icons.


STYLE = """
QMainWindow, QScrollArea, QWidget#page { background: #f7f3fa; }
QWidget { color: #443950; font-family: "Microsoft YaHei UI", "Segoe UI"; font-size: 14px; }
QFrame#card, QFrame#actionCard {
    background: #fffdfd; border: 1px solid #e9deee; border-radius: 20px;
}
QFrame#hint { background: #fff0e8; border: 1px solid #f3dccc; border-radius: 14px; }
QLabel#hintTitle { color: #905d55; font-size: 14px; font-weight: 700; }
QLabel#hintText { color: #805f5a; font-size: 12px; }
QLabel#eyebrow { color: #735299; font-size: 11px; font-weight: 700; letter-spacing: 2px; }
QLabel#heroTitle { color: #422d5d; font-size: 29px; font-weight: 700; }
QLabel#heroSub { color: #69567e; font-size: 13px; }
QLabel#cardTitle { color: #49345c; font-size: 18px; font-weight: 700; }
QLabel#muted { color: #776780; font-size: 12px; }
QLabel#fieldLabel { color: #594b68; font-size: 13px; font-weight: 600; }
QLabel#stateTitle { color: #49345c; font-size: 16px; font-weight: 700; }
QLabel#stateDot { border-radius: 5px; background: #aa9ab6; }
QPushButton, QComboBox, QSpinBox {
    background: #faf6fc; color: #493b57; border: 1px solid #e5d9ed;
    border-radius: 10px; min-height: 22px; padding: 6px 10px;
    selection-background-color: #d6c1f1; selection-color: #352446;
}
QComboBox, QSpinBox { background: #fffaff; }
QComboBox { padding-right: 28px; }
QComboBox::drop-down { width: 25px; border: none; }
QComboBox::down-arrow { image: url(:/icons/chevron-down.svg); width: 13px; height: 13px; }
QSpinBox { padding-right: 26px; }
QSpinBox::up-button, QSpinBox::down-button {
    subcontrol-origin: border; width: 19px; border: none; background: #f3eafa;
}
QSpinBox::up-button { subcontrol-position: top right; border-top-right-radius: 9px; }
QSpinBox::down-button { subcontrol-position: bottom right; border-bottom-right-radius: 9px; }
QSpinBox::up-arrow { image: url(:/icons/chevron-up.svg); width: 11px; height: 11px; }
QSpinBox::down-arrow { image: url(:/icons/chevron-down.svg); width: 11px; height: 11px; }
QPushButton:hover { background: #eee3fa; border-color: #c8afe2; }
QPushButton:pressed { background: #dfcff1; }
QPushButton:focus, QComboBox:focus, QSpinBox:focus { border: 1px solid #9870c5; }
QPushButton#primary {
    background: #8760ba; color: white; border: 1px solid #8760ba;
    font-weight: 700; padding: 10px 20px;
}
QPushButton#primary:hover { background: #7550a8; }
QPushButton#stop { background: #fbe6ed; color: #88465f; border-color: #f0cbd9; padding: 10px 18px; font-weight: 600; }
QPushButton#stop:hover { background: #f6d5e2; }
QPushButton:disabled, QComboBox:disabled, QSpinBox:disabled {
    background: #f3eef5; color: #a397ad; border-color: #e9e1ed;
}
QComboBox QAbstractItemView { background: #fffaff; color: #493b57; selection-background-color: #eadcf8; }
QScrollArea { border: none; }
QScrollBar:vertical { background: #f7f3fa; width: 9px; margin: 3px; }
QScrollBar::handle:vertical { background: #d8c6e7; min-height: 28px; border-radius: 4px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
"""


def star(p: QPainter, x: float, y: float, radius: float, color: str) -> None:
    path = QPainterPath()
    for i in range(8):
        angle = -pi / 2 + i * pi / 4
        r = radius if i % 2 == 0 else radius * .27
        point = QPointF(x + cos(angle) * r, y + sin(angle) * r)
        if i == 0:
            path.moveTo(point)
        else:
            path.lineTo(point)
    path.closeSubpath()
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawPath(path)


class Hero(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedHeight(142)
        row = QHBoxLayout(self)
        row.setContentsMargins(24, 12, 16, 12)
        text = QVBoxLayout()
        text.setSpacing(3)
        for value, name in (("PAW CLICK", "eyebrow"), ("桌面连点器", "heroTitle"),
                            ("让每一次点击，都跟着你的节奏。", "heroSub")):
            label = QLabel(value)
            label.setObjectName(name)
            text.addWidget(label)
        row.addLayout(text)
        row.addStretch()
        row.addSpacing(148)

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor("#ead9fb"))
        gradient.setColorAt(.58, QColor("#f4dff1"))
        gradient.setColorAt(1, QColor("#ffe6df"))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(gradient)
        p.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), 24, 24)
        p.translate(self.width() - 170, 5)
        # Decorative rings and four-point stars sit behind the mascot.
        p.setPen(QPen(QColor("#e7c9e4"), 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QRectF(17, 7, 126, 126))
        p.drawEllipse(QRectF(9, -1, 142, 142))
        star(p, 13, 34, 9, "#a37ac8")
        star(p, 148, 28, 11, "#bd82b5")
        star(p, 151, 99, 6, "#ca8b9f")
        star(p, 19, 104, 5, "#b18bcf")
        outline = QColor("#725387")
        p.setPen(QPen(outline, 2.5, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(QColor("#fff2d9"))
        ears = QPainterPath(QPointF(35, 57))
        ears.lineTo(33, 24)
        ears.quadTo(34, 18, 41, 23)
        ears.lineTo(60, 40)
        ears.lineTo(99, 40)
        ears.lineTo(119, 23)
        ears.quadTo(126, 19, 126, 27)
        ears.lineTo(124, 61)
        ears.closeSubpath()
        p.drawPath(ears)
        p.setBrush(QColor("#f3b9c9"))
        p.setPen(Qt.PenStyle.NoPen)
        for points in (((39, 29), (42, 49), (54, 42)), ((120, 29), (106, 43), (119, 50))):
            path = QPainterPath(QPointF(*points[0]))
            for point in points[1:]:
                path.lineTo(*point)
            path.closeSubpath()
            p.drawPath(path)
        p.setPen(QPen(outline, 2.5))
        p.setBrush(QColor("#fff2d9"))
        p.drawRoundedRect(QRectF(29, 38, 101, 76), 36, 36)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor("#f2b8c5"))
        p.drawEllipse(QRectF(39, 78, 15, 8))
        p.drawEllipse(QRectF(105, 78, 15, 8))
        p.setBrush(outline)
        p.drawEllipse(QRectF(55, 64, 6, 9))
        p.drawEllipse(QRectF(98, 64, 6, 9))
        p.setBrush(QColor("#d68b9d"))
        nose = QPainterPath(QPointF(76, 76))
        nose.quadTo(80, 73, 84, 76)
        nose.quadTo(81, 82, 80, 82)
        nose.quadTo(78, 81, 76, 76)
        p.drawPath(nose)
        p.setPen(QPen(outline, 1.8, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        mouth = QPainterPath(QPointF(80, 81))
        mouth.quadTo(77, 89, 72, 84)
        mouth.moveTo(80, 81)
        mouth.quadTo(84, 89, 89, 84)
        p.drawPath(mouth)
        for x1, x2 in ((31, 43), (116, 128)):
            p.drawLine(QPointF(x1, 75), QPointF(x2, 77))
            p.drawLine(QPointF(x1, 82), QPointF(x2, 81))
        p.setBrush(QColor("#fff2d9"))
        p.setPen(QPen(outline, 2.2))
        p.drawRoundedRect(QRectF(48, 102, 26, 16), 8, 8)
        p.drawRoundedRect(QRectF(87, 102, 26, 16), 8, 8)
        p.setPen(QPen(QColor("#ba91a2"), 1.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        for x in (57, 63, 96, 102):
            p.drawLine(QPointF(x, 110), QPointF(x, 114))


def action_icon(kind: str) -> QIcon:
    pixmap = QPixmap(20, 20)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#ffffff" if kind == "play" else "#88465f"))
    if kind == "play":
        path = QPainterPath(QPointF(6, 3))
        path.lineTo(17, 10)
        path.lineTo(6, 17)
        path.closeSubpath()
        painter.drawPath(path)
    else:
        painter.drawRoundedRect(QRectF(5, 5, 10, 10), 2, 2)
    painter.end()
    return QIcon(pixmap)
