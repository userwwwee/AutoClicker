from threading import Event

from autoclicker.models import Profile
from autoclicker.worker import ClickWorker


def test_finite_count():
    clicks, progress, errors = [], [], []
    worker = ClickWorker(Profile(count=3, interval=10), clicks.append, progress.append, errors.append)
    worker.start()
    worker.thread.join(timeout=2)
    assert not worker.thread.is_alive()
    assert len(clicks) == 3
    assert progress == [1, 2, 3]
    assert errors == [""]


def test_infinite_can_stop_without_waiting_for_interval():
    first = Event()
    errors = []
    worker = ClickWorker(Profile(count=0, interval=3600000),
                         lambda _: first.set(), lambda _: None, errors.append)
    worker.start()
    assert first.wait(2)
    worker.stop()
    worker.thread.join(timeout=2)
    assert not worker.thread.is_alive()
    assert errors == [""]


def test_click_failure_is_reported():
    errors = []

    def fail(_):
        raise RuntimeError("模拟失败")

    worker = ClickWorker(Profile(count=1), fail, lambda _: None, errors.append)
    worker.start()
    worker.thread.join(timeout=2)
    assert errors == ["模拟失败"]
