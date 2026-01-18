# 在线作业系统 - 使用指南

## 学号：3123004702
## 作者：黄舟

## 快速开始

### 1. 安装依赖

```powershell
pip install -r requirements.txt
```

### 2. 配置数据库连接

编辑 `config.py` 文件，修改数据库连接信息（如果需要）

### 3. 运行程序

#### 图形界面版本（推荐）
```powershell
python gui_main.py
# 或使用启动脚本
.\run_gui.ps1
```

#### 命令行版本
```powershell
python main.py
```

## 测试账号

### 学生账号
- 用户名: `student01` 密码: `pass123` (陈同学)
- 用户名: `student02` 密码: `pass123` (刘同学)
- 用户名: `huangzhou` 密码: `pass123` (黄舟 - 您的账号)

### 教师账号
- 用户名: `teacher01` 密码: `pass123` (张教授)
- 用户名: `teacher02` 密码: `pass123` (李老师)

### 管理员账号
- 用户名: `admin` 密码: `admin123`

## 功能说明

### 学生功能
1. 查看已选课程
2. 查看作业列表
3. 提交作业
4. 查看提交记录
5. 查看成绩和反馈

### 教师功能
1. 查看任教课程
2. 发布新作业
3. 查看学生提交
4. 批改作业
5. 查看统计信息

### 管理员功能
1. 系统概览 - 实时统计数据
2. 用户管理 - 增删改查、重置密码
3. 课程管理 - 创建课程、分配教师
4. 选课管理 - 批量添加/删除选课
5. 系统日志 - 查看系统操作记录

## 项目结构

```
OnlineHomeworkSystem/
├── gui_main.py          # 图形界面启动程序 ⭐推荐
├── gui_login.py         # 登录窗口
├── gui_student.py       # 学生窗口
├── gui_teacher.py       # 教师窗口
├── gui_admin.py         # 管理员窗口 ✨新增
├── main.py              # 命令行版本主程序
├── database.py          # 数据库操作模块
├── config.py            # 配置文件
├── test_db.py           # 数据库测试脚本
├── test_admin.py        # 管理员功能测试 ✨新增
├── run_gui.ps1          # GUI启动脚本
├── run.ps1              # 命令行启动脚本
├── requirements.txt     # 依赖列表
└── README.md            # 本文件
```

## 数据库说明

- 数据库名: `OnlineHomeworkSystem_3123004702`
- 所有表都带有学号后缀 `_3123004702_hz`
- 支持的表:
  - User_3123004702_hz (用户表)
  - Course_3123004702_hz (课程表)
  - Assignment_3123004702_hz (作业表)
  - Submission_3123004702_hz (提交表)
  - Grade_3123004702_hz (成绩表)
  - Enrollment_3123004702_hz (选课表)
  - Notification_3123004702_hz (通知表)
  - Attachment_3123004702_hz (附件表)
  - SystemLog_3123004702_hz (系统日志表)

## 注意事项

1. 确保SQL Server服务正在运行
2. 确保已创建数据库和测试数据
3. Windows系统需要安装ODBC Driver for SQL Server

## 开发环境

- Python 3.7+
- SQL Server 2019+
- Windows 10/11

## 联系方式

如有问题，请联系：黄舟 (3123004702)
