param(
    [string]$Python = "py"
)

$ErrorActionPreference = "Stop"
$env:PYTHONUTF8 = "1"
$env:PYTHONIOENCODING = "utf-8"
Set-Location -LiteralPath $PSScriptRoot

function Invoke-BuildCommand {
    param([string]$Executable, [string[]]$Arguments)
    & $Executable @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "命令执行失败，退出码 $LASTEXITCODE"
    }
}

if (-not (Test-Path -LiteralPath ".venv\Scripts\python.exe")) {
    if ($Python -eq "py") {
        Invoke-BuildCommand $Python @("-3", "-m", "venv", ".venv")
    } else {
        Invoke-BuildCommand $Python @("-m", "venv", ".venv")
    }
}
$venvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
Invoke-BuildCommand $venvPython @("-m", "pip", "install", "-e", ".[dev]")
Invoke-BuildCommand $venvPython @("-m", "pytest")
$arguments = @("-m", "PyInstaller", "--noconfirm", "--clean", "--onedir",
    "--windowed", "--name", "AutoClicker")
if (Test-Path -LiteralPath "assets\icon.ico") {
    $arguments += @("--icon", "assets\icon.ico")
} else {
    Write-Host "未找到 assets\icon.ico，将使用默认图标。"
}
$arguments += "run_app.py"
Invoke-BuildCommand $venvPython $arguments
Write-Host "构建完成。请分发 dist\AutoClicker 整个目录。"
