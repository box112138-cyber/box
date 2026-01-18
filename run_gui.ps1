# 在线作业系统 - 图形界面启动脚本
# 学号: 3123004702

Write-Host "================================" -ForegroundColor Cyan
Write-Host "  在线作业系统 GUI v1.0" -ForegroundColor Cyan
Write-Host "  作者: 黄舟 (3123004702)" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# 检查Python
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: 未找到Python" -ForegroundColor Red
    pause
    exit 1
}

Write-Host "Python版本: $pythonVersion" -ForegroundColor Green

# 检查Tkinter
Write-Host "检查Tkinter..." -ForegroundColor Yellow
python -c "import tkinter" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: Tkinter未安装" -ForegroundColor Red
    pause
    exit 1
}

Write-Host "Tkinter已就绪" -ForegroundColor Green

# 检查pyodbc
Write-Host "检查pyodbc..." -ForegroundColor Yellow
python -c "import pyodbc" 2>&1 | Out-Null
if ($LASTEXITCODE -ne 0) {
    Write-Host "安装pyodbc..." -ForegroundColor Yellow
    pip install pyodbc
}

Write-Host "`n启动图形界面..." -ForegroundColor Yellow
Write-Host "================================`n" -ForegroundColor Cyan

python gui_main.py

Write-Host "`n程序已退出" -ForegroundColor Cyan
