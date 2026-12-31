# 连点器

面向 Windows 10/11 的简体中文桌面连点工具。支持多方案、全局快捷键和 JSON 配置文件。仅在用户点击开始或按下开始快捷键后运行，请在允许自动点击的应用中使用。

界面采用接近 Codex 的深色配色，使用兔子应用图标，并将运行控制区固定在底部。

![桌面连点器界面预览](docs/ui-preview.png)

## 功能

- 左键、右键、中键，10 至 3,600,000 毫秒间隔。
- 指定点击次数，或将次数设为 0（界面显示“无限”）。
- 跟随鼠标或使用固定坐标，可获取当前鼠标位置。支持负坐标。
- 创建、重命名、复制、删除和切换方案。至少保留一个方案。
- 配置自动保存，支持导入和导出 JSON。
- 默认 F6 开始、F7 停止。可在界面选择不同的 F1 至 F12 并应用。
- 点击在线程中执行，界面显示运行状态和本轮点击次数。关闭窗口会停止点击并释放监听器。

## 环境和安装

需要 Windows 10/11 和 Python 3.11 或更新版本。建议使用 64 位 Python 3.12。以下命令在项目根目录的 PowerShell 中执行。

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe run_app.py
```

如果安装了其他版本，可将 `py -3.12` 换成对应的 Python 命令。运行测试

```powershell
.\.venv\Scripts\python.exe -m pytest
```

测试使用注入的模拟点击函数，不会向桌面发送鼠标事件。

## 使用

选择或新建方案，设置间隔、次数、按键和位置模式。固定坐标模式下可输入坐标，或点击“获取当前位置”。点击“开始点击”或按 F6 开始，点击“停止”或按 F7 停止。无限模式会持续运行，直至主动停止或关闭窗口。

程序通过 Windows 全局热键注册接口注册快捷键。注册失败或按键重复时，界面会显示提示，开始和停止按钮仍可使用。其他程序可能已注册相同按键，遇到冲突时请换一组快捷键并点击“应用”。部分功能键可能被系统保留。

配置保存在 Windows 的 `%LOCALAPPDATA%\AutoClicker\settings.json`。导入会在确认后替换当前全部方案和快捷键。配置损坏时程序会尝试备份原文件并使用默认方案。

### 显示器和缩放

程序在 Windows 上尝试启用每显示器 DPI 感知，坐标使用桌面坐标系。左侧或上方的显示器可能使用负坐标。不同缩放比例、远程桌面和系统权限可能影响输入行为，请在目标设备上用有限次数验证。操作系统可能限制向高权限窗口发送输入。

## 构建 Windows EXE

在 Windows 上执行

```powershell
.\build_windows.ps1
```

脚本创建或复用 `.venv`，安装依赖、运行测试并使用 PyInstaller 生成 `dist\连点器\连点器.exe`。分发时请保留整个 `dist\连点器` 目录。若希望指定解释器，可执行

```powershell
.\build_windows.ps1 -Python "C:\Path\To\python.exe"
```

若已有虚拟环境，脚本会继续使用它。应用图标位于 `assets\icon.ico`，缺失时使用默认图标。若 PowerShell 执行策略阻止脚本，请按所在组织的规则允许本地脚本运行。

## GitHub

先在 GitHub 创建空仓库，随后在本地执行。将远程地址替换为自己的仓库地址。

```powershell
git init
git add .
git commit -m "Initial AutoClicker release"
git branch -M main
git remote add origin https://github.com/YOUR_NAME/AutoClicker.git
git push -u origin main
```

构建产物、虚拟环境和本地配置已加入忽略列表。界面预览位于 `docs/ui-preview.png`。

## 常见问题

- **快捷键无响应**：查看快捷键区域的提示，尝试更换按键。其他应用可能拦截按键。
- **固定坐标不准确**：检查显示器排列和缩放设置，重新获取位置。
- **无法点击目标窗口**：确认目标允许自动输入，并检查 Windows 权限限制。
- **配置无法保存**：检查本地应用数据目录的写入权限和磁盘空间。
- **构建失败**：确认 Python、网络和虚拟环境可用，查看脚本输出的具体错误。

## 项目结构

- `src/autoclicker/models.py` 负责方案模型和校验。
- `src/autoclicker/storage.py` 负责 JSON 读写。
- `src/autoclicker/worker.py` 负责可停止的后台任务。
- `src/autoclicker/input_service.py` 封装鼠标和快捷键监听。
- `src/autoclicker/ui.py` 提供 Qt 界面。
- `src/autoclicker/window_layout.py` 和 `theme.py` 管理响应式布局与配色。
- `tests/` 包含不发送真实输入的单元测试。

修改 `assets/ui/` 中的 SVG 图标后，可运行以下命令更新嵌入资源。

```powershell
.\.venv\Scripts\pyside6-rcc.exe assets\ui\icons.qrc -o src\autoclicker\resources_rc.py
```

更换应用图标时，可先运行 `.\.venv\Scripts\python.exe tools/create_icon.py 图片路径` 生成 PNG 和多尺寸 ICO，再更新嵌入资源并重新打包。

## Windows 实机验收

安装后检查方案增删改查、切换和重启恢复，导出后重新导入。以较长间隔和有限次数验证三种按键、两种位置模式及 F6/F7。验证无限模式可立即停止，关闭窗口后不再点击。多屏设备上检查负坐标和不同缩放比例。最后在干净的 Windows 环境中运行打包目录内的 EXE。

## 许可证

MIT，见 `LICENSE`。
