from dataclasses import asdict, dataclass, field
from uuid import uuid4


def new_id() -> str:
    return uuid4().hex


@dataclass
class Profile:
    id: str = field(default_factory=new_id)
    name: str = "默认方案"
    interval: int = 100
    count: int = 0
    button: str = "left"
    mode: str = "follow"
    x: int = 0
    y: int = 0

    def validate(self) -> None:
        if not isinstance(self.id, str) or not self.id:
            raise ValueError("方案标识无效")
        if not isinstance(self.name, str) or not self.name.strip() or len(self.name) > 80:
            raise ValueError("方案名称须为 1 至 80 个字符")
        for value, lo, hi, label in (
            (self.interval, 10, 3600000, "间隔"),
            (self.count, 0, 1000000000, "次数"),
            (self.x, -100000, 100000, "X 坐标"),
            (self.y, -100000, 100000, "Y 坐标"),
        ):
            if type(value) is not int or not lo <= value <= hi:
                raise ValueError(f"{label}须为 {lo} 至 {hi} 的整数")
        if self.button not in ("left", "right", "middle") or self.mode not in ("follow", "fixed"):
            raise ValueError("鼠标按键或位置模式无效")


@dataclass
class Settings:
    profiles: list[Profile] = field(default_factory=lambda: [Profile()])
    active_id: str = ""
    start_key: str = "F6"
    stop_key: str = "F7"

    def __post_init__(self) -> None:
        if not self.active_id and self.profiles:
            self.active_id = self.profiles[0].id

    def validate(self) -> None:
        if not self.profiles or len({p.id for p in self.profiles}) != len(self.profiles):
            raise ValueError("方案列表为空或标识重复")
        for profile in self.profiles:
            profile.validate()
        if self.active_id not in {p.id for p in self.profiles}:
            raise ValueError("当前方案无效")
        keys = {f"F{i}" for i in range(1, 13)}
        if self.start_key not in keys or self.stop_key not in keys or self.start_key == self.stop_key:
            raise ValueError("快捷键须为不同的 F1 至 F12")

    def remove(self, profile_id: str) -> None:
        if len(self.profiles) <= 1:
            raise ValueError("至少保留一个方案")
        if profile_id not in {p.id for p in self.profiles}:
            raise ValueError("方案不存在")
        self.profiles = [p for p in self.profiles if p.id != profile_id]
        if self.active_id == profile_id:
            self.active_id = self.profiles[0].id

    def to_dict(self) -> dict:
        self.validate()
        return asdict(self)

    @classmethod
    def from_dict(cls, data: object) -> "Settings":
        if not isinstance(data, dict) or not isinstance(data.get("profiles"), list):
            raise ValueError("配置必须包含方案列表")
        try:
            result = cls(
                profiles=[Profile(**p) for p in data["profiles"]],
                active_id=data.get("active_id", ""),
                start_key=data.get("start_key", "F6"),
                stop_key=data.get("stop_key", "F7"),
            )
            result.validate()
            return result
        except (TypeError, AttributeError) as exc:
            raise ValueError("配置字段格式无效") from exc
