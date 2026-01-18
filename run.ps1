# 在线作业系统 - 启动脚本
# 学号: 3123004702

Write-Host "================================" -ForegroundColor Cyan
Write-Host "  在线作业系统 v1.0" -ForegroundColor Cyan
Write-Host "  作者: 黄舟 (3123004702)" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

# 检查Python是否安装
$pythonVersion = python --version 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "错误: 未找到Python，请先安装Python 3.7+" -ForegroundColor Red
    pause
    exit 1
}

Write-Host "Python版本: $pythonVersion" -ForegroundColor Green

# 检查依赖
Write-Host "`n检查依赖..." -ForegroundColor Yellow
$pipList = pip list 2>&1 | Select-String "pyodbc"
if (-not $pipList) {
    Write-Host "安装依赖 pyodbc..." -ForegroundColor Yellow
    pip install pyodbc
    if ($LASTEXITCODE -ne 0) {
        Write-Host "错误: 依赖安装失败" -ForegroundColor Red
        pause
        exit 1
    }
}

Write-Host "依赖检查完成" -ForegroundColor Green

# 运行程序
Write-Host "`n启动系统..." -ForegroundColor Yellow
Write-Host "================================`n" -ForegroundColor Cyan

python main.py

Write-Host "`n程序已退出" -ForegroundColor Cyan
pause
