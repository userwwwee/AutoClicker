from collections.abc import Callable
import ctypes
from threading import Event, Thread

from .models import Profile


class MouseService:
    def __init__(self):
        from pynput import mouse
        self.mouse = mouse
        self.controller = mouse.Controller()

    def position(self) -> tuple[int, int]:
        x, y = self.controller.position
        return int(x), int(y)

    def click(self, profile: Profile) -> None:
        if profile.mode == "fixed":
            self.controller.position = (profile.x, profile.y)
        button = getattr(self.mouse.Button, profile.button)
        self.controller.click(button, 1)


class Hotkeys:
    """Register Windows hotkeys on a dedicated message-loop thread."""

    def __init__(self):
        self.thread = None
        self.thread_id = None
        self.error = None

    def stop(self) -> None:
        if self.thread is not None:
            if self.thread.is_alive() and self.thread_id is not None:
                from ctypes import wintypes
                user32 = ctypes.WinDLL("user32", use_last_error=True)
                user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT,
                                                     wintypes.WPARAM, wintypes.LPARAM]
                user32.PostThreadMessageW(self.thread_id, 0x0012, 0, 0)
                self.thread.join(timeout=2)
            if self.thread.is_alive():
                raise RuntimeError("快捷键线程尚未退出")
            self.thread = None
            self.thread_id = None

    def start(self, start_key: str, stop_key: str,
              start: Callable[[], None], stop: Callable[[], None]) -> None:
        self.stop()
        if start_key == stop_key:
            raise ValueError("开始和停止快捷键不能相同")
        ready = Event()
        self.error = None
        self.thread = Thread(target=self._listen, args=(start_key, stop_key, start, stop, ready),
                             name="windows-hotkeys", daemon=True)
        self.thread.start()
        if not ready.wait(timeout=3):
            raise RuntimeError("快捷键初始化超时")
        if self.error:
            self.stop()
            raise RuntimeError(self.error)

    def _listen(self, start_key, stop_key, start, stop, ready):
        registered = []
        try:
            from ctypes import wintypes
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            kernel32.GetCurrentThreadId.restype = wintypes.DWORD
            user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
            user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
            user32.PeekMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND,
                                           wintypes.UINT, wintypes.UINT, wintypes.UINT]
            user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND,
                                          wintypes.UINT, wintypes.UINT]
            user32.GetMessageW.restype = ctypes.c_int
            msg = wintypes.MSG()
            # Create the thread message queue before publishing its ID.
            user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)
            self.thread_id = kernel32.GetCurrentThreadId()
            for ident, key in ((1, start_key), (2, stop_key)):
                number = int(key[1:])
                if not 1 <= number <= 12:
                    raise ValueError("快捷键须为 F1 至 F12")
                if not user32.RegisterHotKey(None, ident, 0x4000, 0x70 + number - 1):
                    code = ctypes.get_last_error()
                    raise RuntimeError(f"{key} 注册失败，可能已被占用（Windows 错误 {code}）")
                registered.append(ident)
            ready.set()
            while True:
                result = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
                if result == -1:
                    raise ctypes.WinError(ctypes.get_last_error())
                if result == 0:
                    break
                if msg.message == 0x0312:
                    if msg.wParam == 1:
                        start()
                    elif msg.wParam == 2:
                        stop()
        except Exception as exc:
            self.error = str(exc)
        finally:
            if registered:
                for ident in registered:
                    user32.UnregisterHotKey(None, ident)
            ready.set()
