from collections.abc import Callable
from threading import Event, Thread

from .models import Profile


class ClickWorker:
    """Runs injected click actions off the UI thread. Stop interrupts the delay."""

    def __init__(self, profile: Profile, click: Callable[[Profile], None],
                 progress: Callable[[int], None], finished: Callable[[str], None]):
        profile.validate()
        self.profile = Profile(**vars(profile))
        self.click = click
        self.progress = progress
        self.finished = finished
        self.stop_event = Event()
        self.thread = Thread(target=self._run, name="click-worker", daemon=True)

    def start(self) -> None:
        self.thread.start()

    def stop(self) -> None:
        self.stop_event.set()

    def _run(self) -> None:
        count = 0
        error = ""
        try:
            while not self.stop_event.is_set() and (self.profile.count == 0 or count < self.profile.count):
                self.click(self.profile)
                count += 1
                self.progress(count)
                if self.profile.count and count >= self.profile.count:
                    break
                self.stop_event.wait(self.profile.interval / 1000)
        except Exception as exc:
            error = str(exc) or type(exc).__name__
        finally:
            self.finished(error)
