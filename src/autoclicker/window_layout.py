from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QBoxLayout, QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QSizePolicy, QSpinBox, QVBoxLayout, QWidget,
)

from .theme import Hero, STYLE, action_icon


def label(text: str, name: str) -> QLabel:
    result = QLabel(text)
    result.setObjectName(name)
    return result


def card(title: str, subtitle: str, name: str = "card") -> tuple[QFrame, QVBoxLayout]:
    frame = QFrame()
    frame.setObjectName(name)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(19, 17, 19, 18)
    layout.setSpacing(12)
    layout.addWidget(label(title, "cardTitle"))
    note = label(subtitle, "muted")
    note.setWordWrap(True)
    layout.addWidget(note)
    return frame, layout


def field(title: str, control: QWidget) -> QWidget:
    container = QWidget()
    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(5)
    layout.addWidget(label(title, "fieldLabel"))
    layout.addWidget(control)
    return container


class AdaptiveBody(QWidget):
    def __init__(self):
        super().__init__()
        self.row = QBoxLayout(QBoxLayout.Direction.LeftToRight, self)
        self.row.setContentsMargins(0, 0, 0, 0)
        self.row.setSpacing(14)

    def resizeEvent(self, event):
        direction = (QBoxLayout.Direction.TopToBottom if self.width() < 690
                     else QBoxLayout.Direction.LeftToRight)
        if self.row.direction() != direction:
            self.row.setDirection(direction)
        super().resizeEvent(event)


def build_window(w):
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    page = QWidget()
    page.setObjectName("page")
    layout = QVBoxLayout(page)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(14)
    layout.addWidget(Hero())

    body = AdaptiveBody()
    w.config_box, config = card("点击参数", "设置点击节奏、按键和位置")
    grid = QGridLayout()
    grid.setHorizontalSpacing(12)
    grid.setVerticalSpacing(13)
    w.interval = QSpinBox()
    w.interval.setRange(10, 3600000)
    w.interval.setSuffix(" 毫秒")
    w.count = QSpinBox()
    w.count.setRange(0, 1000000000)
    w.count.setSpecialValueText("无限")
    w.button = QComboBox()
    for text, value in (("左键", "left"), ("右键", "right"), ("中键", "middle")):
        w.button.addItem(text, value)
    w.mode = QComboBox()
    w.mode.addItem("跟随鼠标", "follow")
    w.mode.addItem("固定坐标", "fixed")
    grid.addWidget(field("点击间隔", w.interval), 0, 0)
    grid.addWidget(field("点击次数", w.count), 0, 1)
    grid.addWidget(field("鼠标按键", w.button), 1, 0)
    grid.addWidget(field("位置模式", w.mode), 1, 1)
    grid.setColumnStretch(0, 1)
    grid.setColumnStretch(1, 1)
    config.addLayout(grid)
    w.coords = QWidget()
    coords = QVBoxLayout(w.coords)
    coords.setContentsMargins(0, 0, 0, 0)
    coords.setSpacing(8)
    coords.addWidget(label("固定坐标", "fieldLabel"))
    xy = QHBoxLayout()
    xy.setSpacing(8)
    w.x, w.y = QSpinBox(), QSpinBox()
    for text, spin in (("X", w.x), ("Y", w.y)):
        spin.setRange(-100000, 100000)
        xy.addWidget(label(text, "muted"))
        xy.addWidget(spin, 1)
    coords.addLayout(xy)
    capture = QPushButton("获取当前位置")
    capture.clicked.connect(w.capture_position)
    coords.addWidget(capture)
    config.addWidget(w.coords)
    config.addStretch()
    hint = QFrame()
    hint.setObjectName("hint")
    hint_layout = QVBoxLayout(hint)
    hint_layout.setContentsMargins(13, 10, 13, 10)
    hint_layout.setSpacing(3)
    hint_layout.addWidget(label("小提示", "hintTitle"))
    hint_text = label("次数设为 0 将持续点击，可随时按停止快捷键结束。", "hintText")
    hint_text.setWordWrap(True)
    hint_layout.addWidget(hint_text)
    config.addWidget(hint)
    body.row.addWidget(w.config_box, 3)

    side = QWidget()
    side_layout = QVBoxLayout(side)
    side_layout.setContentsMargins(0, 0, 0, 0)
    side_layout.setSpacing(12)
    w.profile_box, profiles = card("点击方案", "保存和切换常用设置")
    w.profile_combo = QComboBox()
    profiles.addWidget(w.profile_combo)
    actions = QGridLayout()
    actions.setSpacing(6)
    for i, (text, handler) in enumerate((
        ("新建", w.create_profile), ("重命名", w.rename_profile), ("复制", w.copy_profile),
        ("删除", w.delete_profile), ("导入", w.import_settings), ("导出", w.export_settings),
    )):
        button = QPushButton(text)
        button.clicked.connect(handler)
        actions.addWidget(button, i // 3, i % 3)
    profiles.addLayout(actions)
    side_layout.addWidget(w.profile_box)

    w.hot_box, hot = card("全局快捷键", "在其他窗口中也可开始或停止")
    keys = QGridLayout()
    keys.setHorizontalSpacing(8)
    keys.setVerticalSpacing(4)
    w.start_key, w.stop_key = QComboBox(), QComboBox()
    for combo in (w.start_key, w.stop_key):
        combo.addItems([f"F{i}" for i in range(1, 13)])
    keys.addWidget(field("开始", w.start_key), 0, 0)
    keys.addWidget(field("停止", w.stop_key), 0, 1)
    hot.addLayout(keys)
    apply_keys = QPushButton("应用快捷键")
    apply_keys.clicked.connect(w.apply_keys)
    hot.addWidget(apply_keys)
    w.key_status = label("", "muted")
    w.key_status.setWordWrap(True)
    hot.addWidget(w.key_status)
    side_layout.addWidget(w.hot_box)
    body.row.insertWidget(0, side, 2)
    layout.addWidget(body, 1)

    footer = QFrame()
    footer.setObjectName("actionCard")
    controls = QHBoxLayout(footer)
    controls.setContentsMargins(18, 12, 16, 12)
    controls.setSpacing(10)
    w.state_dot = QLabel()
    w.state_dot.setObjectName("stateDot")
    w.state_dot.setFixedSize(10, 10)
    controls.addWidget(w.state_dot)
    status_area = QVBoxLayout()
    status_area.setSpacing(2)
    w.status = label("已停止", "stateTitle")
    w.detail = label("", "muted")
    w.detail.setWordWrap(True)
    w.detail.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
    status_area.addWidget(w.status)
    status_area.addWidget(w.detail)
    controls.addLayout(status_area, 1)
    w.start_button = QPushButton("开始点击")
    w.start_button.setObjectName("primary")
    w.start_button.setIcon(action_icon("play"))
    w.stop_button = QPushButton("停止")
    w.stop_button.setObjectName("stop")
    w.stop_button.setIcon(action_icon("stop"))
    w.start_button.clicked.connect(w.start_clicking)
    w.stop_button.clicked.connect(w.stop_clicking)
    controls.addWidget(w.start_button)
    controls.addWidget(w.stop_button)
    scroll.setWidget(page)
    shell = QWidget()
    shell.setObjectName("page")
    shell_layout = QVBoxLayout(shell)
    shell_layout.setContentsMargins(20, 18, 20, 18)
    shell_layout.setSpacing(14)
    shell_layout.addWidget(scroll, 1)
    shell_layout.addWidget(footer)
    w.setCentralWidget(shell)
    w.setStyleSheet(STYLE)
    w.profile_combo.currentIndexChanged.connect(w.switch_profile)
    for signal in (w.interval.valueChanged, w.count.valueChanged,
                   w.button.currentIndexChanged, w.mode.currentIndexChanged,
                   w.x.valueChanged, w.y.valueChanged):
        signal.connect(w.edit_profile)
    w.set_running(False)
