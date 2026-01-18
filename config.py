"""
在线作业系统 - 配置文件
学号: 3123004702
"""

# 数据库配置
DB_CONFIG = {
    'server': 'localhost',
    'database': 'OnlineHomeworkSystem_3123004702',
    'driver': '{ODBC Driver 17 for SQL Server}',  # 或 '{SQL Server}'
    'trusted_connection': 'yes'  # 使用Windows身份验证
}

# 表名配置
TABLES = {
    'user': 'User_3123004702_hz',
    'course': 'Course_3123004702_hz',
    'assignment': 'Assignment_3123004702_hz',
    'submission': 'Submission_3123004702_hz',
    'grade': 'Grade_3123004702_hz',
    'enrollment': 'Enrollment_3123004702_hz',
    'notification': 'Notification_3123004702_hz',
    'attachment': 'Attachment_3123004702_hz',
    'systemlog': 'SystemLog_3123004702_hz'
}

# 存储过程配置
PROCEDURES = {
    'submit_assignment': 'SP_SubmitAssignment_hz',
    'grade_submission': 'SP_GradeSubmission_hz'
}

# 应用配置
APP_CONFIG = {
    'title': '在线作业系统',
    'version': '1.0',
    'author': '黄舟',
    'student_id': '3123004702'
}
