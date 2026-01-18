# 在线作业系统 - 一键打包脚本
# 学号: 3123004702 | 作者: 黄舟

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  在线作业系统 - 部署包制作工具" -ForegroundColor Cyan
Write-Host "  学号: 3123004702 | 作者: 黄舟" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# 设置路径
$ProjectRoot = "f:\Qcode代码"
$AppFolder = "$ProjectRoot\OnlineHomeworkSystem"
$DeployFolder = "$ProjectRoot\OnlineHomeworkSystem_Deploy"

# 创建部署文件夹
Write-Host "[1/6] 创建部署文件夹..." -ForegroundColor Yellow
if (Test-Path $DeployFolder) {
    Remove-Item -Path $DeployFolder -Recurse -Force
}
New-Item -ItemType Directory -Path $DeployFolder | Out-Null
New-Item -ItemType Directory -Path "$DeployFolder\App" | Out-Null
New-Item -ItemType Directory -Path "$DeployFolder\Database" | Out-Null
New-Item -ItemType Directory -Path "$DeployFolder\Docs" | Out-Null
Write-Host "  ✓ 文件夹创建完成" -ForegroundColor Green

# 复制Python代码
Write-Host "[2/6] 复制Python代码..." -ForegroundColor Yellow
$pyFiles = @(
    "config.py",
    "database.py",
    "gui_main.py",
    "gui_login.py",
    "gui_student.py",
    "gui_teacher.py",
    "gui_admin.py",
    "main.py",
    "test_db.py",
    "test_admin.py",
    "requirements.txt",
    "run_gui.ps1",
    "run.ps1"
)

foreach ($file in $pyFiles) {
    $sourcePath = "$AppFolder\$file"
    if (Test-Path $sourcePath) {
        Copy-Item -Path $sourcePath -Destination "$DeployFolder\App\" -Force
        Write-Host "  ✓ $file" -ForegroundColor Green
    } else {
        Write-Host "  ⚠ 未找到: $file" -ForegroundColor Red
    }
}

# 复制SQL脚本
Write-Host "[3/6] 复制SQL脚本..." -ForegroundColor Yellow
$sqlFiles = @(
    "OnlineHomeworkSystem_Fixed.sql",
    "OnlineHomeworkSystem_Enhancement.sql"
)

foreach ($file in $sqlFiles) {
    $sourcePath = "$ProjectRoot\$file"
    if (Test-Path $sourcePath) {
        Copy-Item -Path $sourcePath -Destination "$DeployFolder\Database\" -Force
        Write-Host "  ✓ $file" -ForegroundColor Green
    } else {
        Write-Host "  ⚠ 未找到: $file" -ForegroundColor Red
    }
}

# 复制文档
Write-Host "[4/6] 复制文档..." -ForegroundColor Yellow
$docFiles = @(
    "README.md",
    "GUI使用指南.md",
    "管理员使用指南.md",
    "项目总结.md",
    "部署指南.md"
)

foreach ($file in $docFiles) {
    $sourcePath = "$AppFolder\$file"
    if (Test-Path $sourcePath) {
        Copy-Item -Path $sourcePath -Destination "$DeployFolder\Docs\" -Force
        Write-Host "  ✓ $file" -ForegroundColor Green
    } else {
        Write-Host "  ⚠ 未找到: $file" -ForegroundColor Red
    }
}

# 创建快速启动说明
Write-Host "[5/6] 创建快速启动说明..." -ForegroundColor Yellow
$quickStart = @"
===============================================
  在线作业系统 - 快速部署指南
  学号: 3123004702 | 作者: 黄舟
===============================================

📋 部署前准备：
1. 安装 SQL Server 2019 或更高版本
2. 安装 Python 3.7 或更高版本  
3. 安装 ODBC Driver 17 for SQL Server

🚀 快速部署步骤：

第一步：创建数据库
-----------------
1. 打开 SQL Server Management Studio (SSMS)
2. 连接到本地服务器
3. 依次执行 Database 文件夹中的SQL脚本：
   - OnlineHomeworkSystem_Fixed.sql
   - OnlineHomeworkSystem_Enhancement.sql

第二步：安装Python依赖
--------------------
1. 打开 PowerShell
2. 进入 App 文件夹
3. 执行: pip install pyodbc

第三步：配置数据库连接
--------------------
1. 打开 App\config.py
2. 检查数据库连接配置（默认使用本地Windows身份验证）

第四步：测试连接
--------------
1. 在 App 文件夹中执行:
   python test_db.py
2. 看到 "✓ 数据库连接成功" 表示配置正确

第五步：启动系统
--------------
执行: python gui_main.py

🔑 默认账号：
管理员: admin / admin123
教师: teacher01 / pass123
学生: huangzhou / pass123

📚 详细文档：
请查看 Docs 文件夹中的详细文档

🆘 遇到问题？
请查看 Docs\部署指南.md

===============================================
"@

$quickStart | Out-File -FilePath "$DeployFolder\快速开始.txt" -Encoding UTF8
Write-Host "  ✓ 快速启动说明已创建" -ForegroundColor Green

# 显示部署包信息
Write-Host "[6/6] 生成部署包信息..." -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  部署包制作完成！" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📦 部署包位置：" -ForegroundColor Yellow
Write-Host "  $DeployFolder" -ForegroundColor White
Write-Host ""
Write-Host "📁 文件夹结构：" -ForegroundColor Yellow
Write-Host "  App/         - Python代码和脚本" -ForegroundColor White
Write-Host "  Database/    - SQL数据库脚本" -ForegroundColor White
Write-Host "  Docs/        - 使用文档" -ForegroundColor White
Write-Host ""

# 统计文件数量
$appCount = (Get-ChildItem "$DeployFolder\App").Count
$dbCount = (Get-ChildItem "$DeployFolder\Database").Count
$docCount = (Get-ChildItem "$DeployFolder\Docs").Count

Write-Host "📊 文件统计：" -ForegroundColor Yellow
Write-Host "  App 文件夹: $appCount 个文件" -ForegroundColor White
Write-Host "  Database 文件夹: $dbCount 个文件" -ForegroundColor White
Write-Host "  Docs 文件夹: $docCount 个文件" -ForegroundColor White
Write-Host ""

# 询问是否压缩
Write-Host "💾 是否压缩为ZIP文件？(Y/N): " -ForegroundColor Yellow -NoNewline
$compress = Read-Host

if ($compress -eq "Y" -or $compress -eq "y") {
    Write-Host ""
    Write-Host "正在压缩..." -ForegroundColor Yellow
    $zipPath = "$ProjectRoot\OnlineHomeworkSystem_Deploy.zip"
    
    if (Test-Path $zipPath) {
        Remove-Item $zipPath -Force
    }
    
    Compress-Archive -Path "$DeployFolder\*" -DestinationPath $zipPath -Force
    
    $zipSize = [math]::Round((Get-Item $zipPath).Length / 1MB, 2)
    
    Write-Host ""
    Write-Host "✓ 压缩完成！" -ForegroundColor Green
    Write-Host "  文件位置: $zipPath" -ForegroundColor White
    Write-Host "  文件大小: $zipSize MB" -ForegroundColor White
    Write-Host ""
    Write-Host "🎁 现在可以将ZIP文件发送到其他电脑了！" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  打包完成！按任意键退出..." -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Cyan

$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
