from dataclasses import replace
from datetime import datetime
from pathlib import Path
import shutil

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtWidgets import QFileDialog, QInputDialog, QMainWindow, QMessageBox

from .input_service import Hotkeys, MouseService
from .models import Profile, Settings, new_id
from .storage import default_path, load_settings, save_settings
from .worker import ClickWorker
from .window_layout import build_window


class Events(QObject):
    start = Signal()
    stop = Signal()
    progress = Signal(int)
    finished = Signal(str)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("桌面连点器")
        self.resize(900, 760)
        self.setMinimumSize(520, 460)
        self.last_count = 0
        self.path = default_path()
        self.settings = Settings()
        self.worker = None
        self.mouse = None
        self.hotkeys = Hotkeys()
        self.events = Events(self)
        self.events.start.connect(self.start_clicking)
        self.events.stop.connect(self.stop_clicking)
        self.events.progress.connect(self.update_count)
        self.events.finished.connect(self.on_finished)
        self.loading = False
        self.startup_warning = ""
        if self.path.exists():
            try:
                self.settings = load_settings(self.path)
            except (OSError, ValueError) as exc:
                try:
                    backup = self.path.with_name("settings-invalid-" + datetime.now().strftime("%Y%m%d-%H%M%S-%f") + ".json")
                    shutil.copy2(self.path, backup)
                    self.startup_warning = f"配置读取失败，已备份原文件并使用默认方案。\n{exc}"
                except OSError:
                    self.startup_warning = f"配置读取失败，原文件无法备份。请检查文件权限。\n{exc}"
        self.build_ui()
        self.refresh()
        self.register_hotkeys()
        self.hotkey_check = QTimer(self)
        self.hotkey_check.setInterval(1000)
        self.hotkey_check.timeout.connect(self.check_hotkeys)
        self.hotkey_check.start()
        if self.startup_warning:
            QMessageBox.warning(self, "配置提示", self.startup_warning)

    def build_ui(self):
        build_window(self)

    def current(self) -> Profile:
        return next(p for p in self.settings.profiles if p.id == self.settings.active_id)

    def refresh(self):
        self.loading = True
        try:
            self.profile_combo.clear()
            for p in self.settings.profiles:
                self.profile_combo.addItem(p.name, p.id)
            self.profile_combo.setCurrentIndex(self.profile_combo.findData(self.settings.active_id))
            p = self.current()
            self.interval.setValue(p.interval)
            self.count.setValue(p.count)
            self.button.setCurrentIndex(self.button.findData(p.button))
            self.mode.setCurrentIndex(self.mode.findData(p.mode))
            self.x.setValue(p.x)
            self.y.setValue(p.y)
            self.coords.setEnabled(p.mode == "fixed")
            self.start_key.setCurrentText(self.settings.start_key)
            self.stop_key.setCurrentText(self.settings.stop_key)
            self.update_count(0)
        finally:
            self.loading = False

    def persist(self):
        try:
            save_settings(self.path, self.settings)
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "保存失败", str(exc))

    def switch_profile(self):
        if not self.loading and self.profile_combo.currentData():
            self.settings.active_id = self.profile_combo.currentData()
            self.refresh()
            self.persist()

    def edit_profile(self):
        if self.loading:
            return
        p = self.current()
        p.interval, p.count = self.interval.value(), self.count.value()
        p.button, p.mode = self.button.currentData(), self.mode.currentData()
        p.x, p.y = self.x.value(), self.y.value()
        self.coords.setEnabled(p.mode == "fixed")
        self.persist()

    def name_dialog(self, initial=""):
        name, ok = QInputDialog.getText(self, "方案名称", "请输入名称", text=initial)
        name = name.strip()
        if ok and name:
            if len(name) > 80:
                QMessageBox.warning(self, "名称无效", "名称最多 80 个字符。")
            else:
                return name
        return None

    def create_profile(self):
        if name := self.name_dialog():
            p = Profile(name=name)
            self.settings.profiles.append(p)
            self.settings.active_id = p.id
            self.refresh()
            self.persist()

    def rename_profile(self):
        if name := self.name_dialog(self.current().name):
            self.current().name = name
            self.refresh()
            self.persist()

    def copy_profile(self):
        p = self.current()
        name = self.name_dialog((p.name[:76] + " 副本"))
        if name:
            copy = replace(p, id=new_id(), name=name)
            self.settings.profiles.append(copy)
            self.settings.active_id = copy.id
            self.refresh()
            self.persist()

    def delete_profile(self):
        if len(self.settings.profiles) == 1:
            QMessageBox.information(self, "无法删除", "至少保留一个方案。")
            return
        if QMessageBox.question(self, "删除方案", "确定删除当前方案？") == QMessageBox.Yes:
            self.settings.remove(self.settings.active_id)
            self.refresh()
            self.persist()

    def import_settings(self):
        filename, _ = QFileDialog.getOpenFileName(self, "导入配置", "", "JSON (*.json)")
        if not filename:
            return
        try:
            settings = load_settings(Path(filename))
        except (OSError, ValueError) as exc:
            QMessageBox.warning(self, "导入失败", str(exc))
            return
        if QMessageBox.question(self, "导入配置", "导入将替换当前全部方案，继续？") != QMessageBox.Yes:
            return
        self.settings = settings
        self.refresh()
        self.persist()
        self.register_hotkeys()

    def export_settings(self):
        filename, _ = QFileDialog.getSaveFileName(self, "导出配置", "autoclicker.json", "JSON (*.json)")
        if filename:
            try:
                save_settings(Path(filename), self.settings)
            except (OSError, ValueError) as exc:
                QMessageBox.warning(self, "导出失败", str(exc))

    def get_mouse(self):
        if self.mouse is None:
            self.mouse = MouseService()
        return self.mouse

    def capture_position(self):
        try:
            x, y = self.get_mouse().position()
            self.x.setValue(x)
            self.y.setValue(y)
        except Exception as exc:
            QMessageBox.warning(self, "获取位置失败", str(exc))

    def apply_keys(self):
        a, b = self.start_key.currentText(), self.stop_key.currentText()
        if a == b:
            QMessageBox.warning(self, "快捷键冲突", "开始和停止快捷键必须不同。")
            return
        self.settings.start_key, self.settings.stop_key = a, b
        self.persist()
        self.register_hotkeys()

    def register_hotkeys(self):
        try:
            self.hotkeys.start(self.settings.start_key, self.settings.stop_key,
                               self.events.start.emit, self.events.stop.emit)
            self.key_status.setText(f"开始 {self.settings.start_key} · 停止 {self.settings.stop_key}")
        except Exception as exc:
            self.key_status.setText(f"快捷键监听失败，请使用按钮。{exc}")

    def check_hotkeys(self):
        thread = self.hotkeys.thread
        if thread is not None and not thread.is_alive():
            self.key_status.setText(f"快捷键监听已停止，请重新应用或使用按钮。{self.hotkeys.error or ''}")
            self.hotkeys.stop()

    def set_running(self, running):
        self.start_button.setEnabled(not running)
        self.stop_button.setEnabled(running)
        self.profile_box.setEnabled(not running)
        self.config_box.setEnabled(not running)
        self.hot_box.setEnabled(not running)
        color = "#70b69b" if running else "#b5a1c4"
        self.state_dot.setStyleSheet(f"background: {color}; border-radius: 5px;")

    def update_count(self, count):
        self.last_count = count
        self.status.setText("运行中" if self.worker else "已停止")
        self.detail.setText(f"{self.current().name} · 已点击 {count} 次")

    def start_clicking(self):
        if self.worker is not None:
            return
        try:
            mouse = self.get_mouse()
            self.worker = ClickWorker(self.current(), mouse.click, self.events.progress.emit,
                                      self.events.finished.emit)
            self.set_running(True)
            self.update_count(0)
            self.worker.start()
        except Exception as exc:
            self.worker = None
            self.set_running(False)
            QMessageBox.warning(self, "启动失败", str(exc))

    def stop_clicking(self):
        if self.worker:
            self.worker.stop()

    def on_finished(self, error):
        self.worker = None
        self.set_running(False)
        self.update_count(self.last_count)
        if error:
            QMessageBox.warning(self, "点击失败", error)

    def closeEvent(self, event):
        if self.worker:
            self.worker.stop()
            self.worker.thread.join(timeout=2)
            if self.worker.thread.is_alive():
                QMessageBox.warning(self, "正在停止", "点击线程尚未结束，请稍后关闭。")
                event.ignore()
                return
        try:
            self.hotkeys.stop()
        except RuntimeError as exc:
            QMessageBox.warning(self, "快捷键停止失败", str(exc))
            event.ignore()
            return
        event.accept()
