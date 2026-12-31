"""Dark, restrained desktop styling inspired by Codex."""
from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget

from . import resources_rc  # Register embedded icons and the rabbit artwork.


STYLE = """
QMainWindow, QScrollArea, QWidget#page { background: #17181b; }
QWidget { color: #e5e7eb; font-family: "Segoe UI", "Microsoft YaHei UI"; font-size: 14px; }
QWidget#topBar { background: #202125; border: 1px solid #303238; border-radius: 12px; }
QLabel#brandTitle { color: #f4f4f5; font-size: 22px; font-weight: 700; }
QLabel#brandSub, QLabel#muted { color: #a4a7b0; font-size: 12px; }
QFrame#card, QFrame#actionCard {
    background: #202125; border: 1px solid #33353b; border-radius: 14px;
}
QFrame#hint { background: #252a36; border: 1px solid #343d51; border-radius: 10px; }
QLabel#hintTitle { color: #c4d0ff; font-size: 14px; font-weight: 700; }
QLabel#hintText { color: #aebbd7; font-size: 12px; }
QLabel#cardTitle { color: #f0f1f3; font-size: 17px; font-weight: 700; }
QLabel#fieldLabel { color: #c6c8d0; font-size: 13px; font-weight: 600; }
QLabel#stateTitle { color: #f0f1f3; font-size: 16px; font-weight: 700; }
QLabel#stateDot { border-radius: 5px; background: #777d89; }
QPushButton, QComboBox, QSpinBox {
    background: #292b30; color: #e1e3e8; border: 1px solid #3a3d45;
    border-radius: 8px; min-height: 22px; padding: 6px 10px;
    selection-background-color: #5267a5; selection-color: white;
}
QComboBox { padding-right: 28px; }
QComboBox::drop-down { width: 25px; border: none; }
QComboBox::down-arrow { image: url(:/icons/chevron-down.svg); width: 13px; height: 13px; }
QSpinBox { padding-right: 26px; }
QSpinBox::up-button, QSpinBox::down-button {
    subcontrol-origin: border; width: 19px; border: none; background: #32353c;
}
QSpinBox::up-button { subcontrol-position: top right; border-top-right-radius: 7px; }
QSpinBox::down-button { subcontrol-position: bottom right; border-bottom-right-radius: 7px; }
QSpinBox::up-arrow { image: url(:/icons/chevron-up.svg); width: 11px; height: 11px; }
QSpinBox::down-arrow { image: url(:/icons/chevron-down.svg); width: 11px; height: 11px; }
QPushButton:hover { background: #343740; border-color: #50545f; }
QPushButton:pressed { background: #3c4049; }
QPushButton:focus, QComboBox:focus, QSpinBox:focus { border: 1px solid #849af0; }
QPushButton#primary {
    background: #a4b5ff; color: #17213b; border: 1px solid #a4b5ff;
    font-weight: 700; padding: 10px 20px;
}
QPushButton#primary:hover { background: #bdc9ff; }
QPushButton#stop { background: #303238; color: #e0e2e7; padding: 10px 18px; font-weight: 600; }
QPushButton#stop:hover { background: #3b3e46; }
QPushButton:disabled, QComboBox:disabled, QSpinBox:disabled,
QPushButton#primary:disabled, QPushButton#stop:disabled {
    background: #24252a; color: #737783; border-color: #30323a;
}
QComboBox QAbstractItemView { background: #292b30; color: #e1e3e8; selection-background-color: #414b70; }
QScrollArea { border: none; }
QScrollBar:vertical { background: #17181b; width: 9px; margin: 3px; }
QScrollBar::handle:vertical { background: #484b54; min-height: 28px; border-radius: 4px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
"""


def app_icon() -> QIcon:
    return QIcon(":/brand/icon.png")


class Hero(QWidget):
    """Compact application header."""

    def __init__(self):
        super().__init__()
        self.setObjectName("topBar")
        self.setFixedHeight(76)
        row = QHBoxLayout(self)
        row.setContentsMargins(14, 10, 16, 10)
        row.setSpacing(12)
        avatar = QLabel()
        avatar.setPixmap(QPixmap(":/brand/icon.png").scaled(
            44, 44, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        row.addWidget(avatar)
        text = QVBoxLayout()
        text.setSpacing(1)
        for value, name in (("连点器", "brandTitle"), ("桌面自动点击工具", "brandSub")):
            item = QLabel(value)
            item.setObjectName(name)
            text.addWidget(item)
        row.addLayout(text)
        row.addStretch()


def action_icon(kind: str) -> QIcon:
    pixmap = QPixmap(20, 20)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setPen(Qt.PenStyle.NoPen)
    painter.setBrush(QColor("#17213b" if kind == "play" else "#d0d3db"))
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
