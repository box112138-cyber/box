"""
数据库操作模块
负责数据库连接和基础CRUD操作
"""

import pyodbc
from config import DB_CONFIG, TABLES
from typing import List, Dict, Optional, Tuple


class Database:
    """数据库连接和操作类"""
    
    def __init__(self):
        self.conn = None
        self.cursor = None
        
    def connect(self) -> bool:
        """建立数据库连接"""
        try:
            conn_str = (
                f"DRIVER={DB_CONFIG['driver']};"
                f"SERVER={DB_CONFIG['server']};"
                f"DATABASE={DB_CONFIG['database']};"
                f"Trusted_Connection={DB_CONFIG['trusted_connection']};"
            )
            self.conn = pyodbc.connect(conn_str)
            self.cursor = self.conn.cursor()
            print("✓ 数据库连接成功")
            return True
        except pyodbc.Error as e:
            print(f"✗ 数据库连接失败: {e}")
            return False
    
    def close(self):
        """关闭数据库连接"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
            print("✓ 数据库连接已关闭")
    
    def execute_query(self, query: str, params: tuple = None) -> List[Tuple]:
        """执行查询并返回结果"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            return self.cursor.fetchall()
        except pyodbc.Error as e:
            print(f"✗ 查询执行失败: {e}")
            return []
    
    def execute_non_query(self, query: str, params: tuple = None) -> bool:
        """执行非查询语句（INSERT/UPDATE/DELETE）"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.conn.commit()
            return True
        except pyodbc.Error as e:
            print(f"✗ 操作失败: {e}")
            self.conn.rollback()
            return False
    
    def call_procedure(self, proc_name: str, params: tuple) -> bool:
        """调用存储过程"""
        try:
            placeholders = ','.join(['?' for _ in params])
            query = f"EXEC {proc_name} {placeholders}"
            self.cursor.execute(query, params)
            self.conn.commit()
            return True
        except pyodbc.Error as e:
            print(f"✗ 存储过程调用失败: {e}")
            self.conn.rollback()
            return False
    
    # ==================== 用户相关操作 ====================
    
    def verify_user(self, username: str, password: str) -> Optional[Dict]:
        """验证用户登录"""
        query = f"""
            SELECT user_id, username, role, real_name, email
            FROM {TABLES['user']}
            WHERE username = ? AND password = ?
        """
        result = self.execute_query(query, (username, password))
        if result:
            row = result[0]
            return {
                'user_id': row[0],
                'username': row[1],
                'role': row[2],
                'real_name': row[3],
                'email': row[4]
            }
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """根据ID获取用户信息"""
        query = f"SELECT * FROM {TABLES['user']} WHERE user_id = ?"
        result = self.execute_query(query, (user_id,))
        if result:
            row = result[0]
            return {
                'user_id': row[0],
                'username': row[1],
                'role': row[3],
                'real_name': row[4],
                'email': row[5]
            }
        return None
    
    # ==================== 课程相关操作 ====================
    
    def get_courses_by_teacher(self, teacher_id: int) -> List[Dict]:
        """获取教师的所有课程"""
        query = f"""
            SELECT course_code, course_name, description, credit, semester
            FROM {TABLES['course']}
            WHERE teacher_id = ?
        """
        results = self.execute_query(query, (teacher_id,))
        courses = []
        for row in results:
            courses.append({
                'course_code': row[0],
                'course_name': row[1],
                'description': row[2],
                'credit': row[3],
                'semester': row[4]
            })
        return courses
    
    def get_enrolled_courses(self, student_id: int) -> List[Dict]:
        """获取学生选修的所有课程"""
        query = f"""
            SELECT c.course_code, c.course_name, c.description, c.credit, c.semester,
                   u.real_name as teacher_name
            FROM {TABLES['enrollment']} e
            JOIN {TABLES['course']} c ON e.course_code = c.course_code
            JOIN {TABLES['user']} u ON c.teacher_id = u.user_id
            WHERE e.student_id = ? AND e.status = 'active'
        """
        results = self.execute_query(query, (student_id,))
        courses = []
        for row in results:
            courses.append({
                'course_code': row[0],
                'course_name': row[1],
                'description': row[2],
                'credit': row[3],
                'semester': row[4],
                'teacher_name': row[5]
            })
        return courses
    
    # ==================== 作业相关操作 ====================
    
    def get_assignments_by_course(self, course_code: str) -> List[Dict]:
        """获取课程的所有作业"""
        query = f"""
            SELECT assign_id, title, description, due_date, max_score
            FROM {TABLES['assignment']}
            WHERE course_code = ?
            ORDER BY due_date DESC
        """
        results = self.execute_query(query, (course_code,))
        assignments = []
        for row in results:
            assignments.append({
                'assign_id': row[0],
                'title': row[1],
                'description': row[2],
                'due_date': row[3],
                'max_score': row[4]
            })
        return assignments
    
    def create_assignment(self, assign_id: int, course_code: str, title: str,
                         description: str, due_date: str, max_score: float) -> bool:
        """创建新作业"""
        query = f"""
            INSERT INTO {TABLES['assignment']}
            (assign_id, course_code, title, description, due_date, max_score, created_at)
            VALUES (?, ?, ?, ?, ?, ?, GETDATE())
        """
        return self.execute_non_query(query, (assign_id, course_code, title,
                                              description, due_date, max_score))
    
    # ==================== 提交相关操作 ====================
    
    def get_student_submissions(self, student_id: int, course_code: str = None) -> List[Dict]:
        """获取学生的作业提交记录"""
        if course_code:
            query = f"""
                SELECT s.submission_id, a.title, s.submit_time, s.status,
                       g.score, g.feedback, a.assign_id
                FROM {TABLES['submission']} s
                JOIN {TABLES['assignment']} a ON s.assign_id = a.assign_id
                LEFT JOIN {TABLES['grade']} g ON s.submission_id = g.submission_id
                WHERE s.student_id = ? AND a.course_code = ?
                ORDER BY s.submit_time DESC
            """
            params = (student_id, course_code)
        else:
            query = f"""
                SELECT s.submission_id, a.title, s.submit_time, s.status,
                       g.score, g.feedback, a.assign_id
                FROM {TABLES['submission']} s
                JOIN {TABLES['assignment']} a ON s.assign_id = a.assign_id
                LEFT JOIN {TABLES['grade']} g ON s.submission_id = g.submission_id
                WHERE s.student_id = ?
                ORDER BY s.submit_time DESC
            """
            params = (student_id,)
        
        results = self.execute_query(query, params)
        submissions = []
        for row in results:
            submissions.append({
                'submission_id': row[0],
                'assignment_title': row[1],
                'submit_time': row[2],
                'status': row[3],
                'score': row[4],
                'feedback': row[5],
                'assign_id': row[6]
            })
        return submissions
    
    def submit_assignment(self, submission_id: int, assign_id: int,
                         student_id: int, content: str) -> bool:
        """提交作业"""
        query = f"""
            INSERT INTO {TABLES['submission']}
            (submission_id, assign_id, student_id, content, submit_time, status)
            VALUES (?, ?, ?, ?, GETDATE(), 'submitted')
        """
        return self.execute_non_query(query, (submission_id, assign_id, student_id, content))
    
    # ==================== 成绩相关操作 ====================
    
    def grade_submission(self, grade_id: int, submission_id: int,
                        score: float, graded_by: int, feedback: str = '') -> bool:
        """批改作业"""
        # 插入成绩记录
        query1 = f"""
            INSERT INTO {TABLES['grade']}
            (grade_id, submission_id, score, graded_by, feedback, graded_at)
            VALUES (?, ?, ?, ?, ?, GETDATE())
        """
        # 更新提交状态
        query2 = f"""
            UPDATE {TABLES['submission']}
            SET status = 'graded'
            WHERE submission_id = ?
        """
        
        success1 = self.execute_non_query(query1, (grade_id, submission_id, score, graded_by, feedback))
        success2 = self.execute_non_query(query2, (submission_id,))
        
        return success1 and success2
    
    def get_course_submissions(self, course_code: str) -> List[Dict]:
        """获取课程所有作业提交"""
        query = f"""
            SELECT s.submission_id, a.title, u.real_name, s.submit_time,
                   s.status, g.score, s.assign_id, s.student_id
            FROM {TABLES['submission']} s
            JOIN {TABLES['assignment']} a ON s.assign_id = a.assign_id
            JOIN {TABLES['user']} u ON s.student_id = u.user_id
            LEFT JOIN {TABLES['grade']} g ON s.submission_id = g.submission_id
            WHERE a.course_code = ?
            ORDER BY s.submit_time DESC
        """
        results = self.execute_query(query, (course_code,))
        submissions = []
        for row in results:
            submissions.append({
                'submission_id': row[0],
                'assignment_title': row[1],
                'student_name': row[2],
                'submit_time': row[3],
                'status': row[4],
                'score': row[5],
                'assign_id': row[6],
                'student_id': row[7]
            })
        return submissions
    
    # ==================== 统计查询 ====================
    
    def get_student_stats(self, student_id: int) -> Dict:
        """获取学生统计信息"""
        query = f"""
            SELECT 
                COUNT(DISTINCT e.course_code) as course_count,
                COUNT(DISTINCT s.submission_id) as submission_count,
                AVG(g.score) as avg_score
            FROM {TABLES['user']} u
            LEFT JOIN {TABLES['enrollment']} e ON u.user_id = e.student_id
            LEFT JOIN {TABLES['submission']} s ON u.user_id = s.student_id
            LEFT JOIN {TABLES['grade']} g ON s.submission_id = g.submission_id
            WHERE u.user_id = ?
            GROUP BY u.user_id
        """
        result = self.execute_query(query, (student_id,))
        if result:
            row = result[0]
            return {
                'course_count': row[0] or 0,
                'submission_count': row[1] or 0,
                'avg_score': float(row[2]) if row[2] else 0.0
            }
        return {'course_count': 0, 'submission_count': 0, 'avg_score': 0.0}
    
    def get_next_id(self, table_name: str, id_column: str) -> int:
        """获取下一个可用ID"""
        query = f"SELECT MAX({id_column}) FROM {table_name}"
        result = self.execute_query(query)
        if result and result[0][0]:
            return result[0][0] + 1
        return 1
    
    # ==================== 管理员相关操作 ====================
    
    def get_all_users(self, role: str = None) -> List[Dict]:
        """获取所有用户列表"""
        if role:
            query = f"""
                SELECT user_id, username, role, real_name, email, created_at
                FROM {TABLES['user']}
                WHERE role = ?
                ORDER BY user_id
            """
            results = self.execute_query(query, (role,))
        else:
            query = f"""
                SELECT user_id, username, role, real_name, email, created_at
                FROM {TABLES['user']}
                ORDER BY user_id
            """
            results = self.execute_query(query)
        
        users = []
        for row in results:
            users.append({
                'user_id': row[0],
                'username': row[1],
                'role': row[2],
                'real_name': row[3],
                'email': row[4],
                'created_at': row[5]
            })
        return users
    
    def create_user(self, user_id: int, username: str, password: str,
                   role: str, real_name: str, email: str = '') -> bool:
        """创建新用户"""
        query = f"""
            INSERT INTO {TABLES['user']}
            (user_id, username, password, role, real_name, email, created_at)
            VALUES (?, ?, ?, ?, ?, ?, GETDATE())
        """
        return self.execute_non_query(query, (user_id, username, password, role, real_name, email))
    
    def update_user(self, user_id: int, username: str, role: str,
                   real_name: str, email: str) -> bool:
        """更新用户信息"""
        query = f"""
            UPDATE {TABLES['user']}
            SET username = ?, role = ?, real_name = ?, email = ?
            WHERE user_id = ?
        """
        return self.execute_non_query(query, (username, role, real_name, email, user_id))
    
    def delete_user(self, user_id: int) -> bool:
        """删除用户"""
        query = f"DELETE FROM {TABLES['user']} WHERE user_id = ?"
        return self.execute_non_query(query, (user_id,))
    
    def reset_password(self, user_id: int, new_password: str) -> bool:
        """重置用户密码"""
        query = f"UPDATE {TABLES['user']} SET password = ? WHERE user_id = ?"
        return self.execute_non_query(query, (new_password, user_id))
    
    def get_all_courses(self) -> List[Dict]:
        """获取所有课程"""
        query = f"""
            SELECT c.course_code, c.course_name, c.description, c.credit,
                   c.semester, u.real_name as teacher_name, c.teacher_id
            FROM {TABLES['course']} c
            LEFT JOIN {TABLES['user']} u ON c.teacher_id = u.user_id
            ORDER BY c.course_code
        """
        results = self.execute_query(query)
        courses = []
        for row in results:
            courses.append({
                'course_code': row[0],
                'course_name': row[1],
                'description': row[2],
                'credit': row[3],
                'semester': row[4],
                'teacher_name': row[5],
                'teacher_id': row[6]
            })
        return courses
    
    def create_course(self, course_code: str, course_name: str, description: str,
                     credit: int, semester: str, teacher_id: int) -> bool:
        """创建新课程"""
        query = f"""
            INSERT INTO {TABLES['course']}
            (course_code, course_name, description, credit, semester, teacher_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        return self.execute_non_query(query, (course_code, course_name, description,
                                              credit, semester, teacher_id))
    
    def update_course(self, course_code: str, course_name: str, description: str,
                     credit: int, semester: str, teacher_id: int) -> bool:
        """更新课程信息"""
        query = f"""
            UPDATE {TABLES['course']}
            SET course_name = ?, description = ?, credit = ?, semester = ?, teacher_id = ?
            WHERE course_code = ?
        """
        return self.execute_non_query(query, (course_name, description, credit,
                                              semester, teacher_id, course_code))
    
    def delete_course(self, course_code: str) -> bool:
        """删除课程"""
        query = f"DELETE FROM {TABLES['course']} WHERE course_code = ?"
        return self.execute_non_query(query, (course_code,))
    
    def get_all_enrollments(self) -> List[Dict]:
        """获取所有选课记录"""
        query = f"""
            SELECT e.enroll_id, e.course_code, c.course_name,
                   u.user_id, u.real_name as student_name, e.enroll_date, e.status
            FROM {TABLES['enrollment']} e
            JOIN {TABLES['course']} c ON e.course_code = c.course_code
            JOIN {TABLES['user']} u ON e.student_id = u.user_id
            ORDER BY e.enroll_date DESC
        """
        results = self.execute_query(query)
        enrollments = []
        for row in results:
            enrollments.append({
                'enroll_id': row[0],
                'course_code': row[1],
                'course_name': row[2],
                'student_id': row[3],
                'student_name': row[4],
                'enroll_date': row[5],
                'status': row[6]
            })
        return enrollments
    
    def create_enrollment(self, enroll_id: int, student_id: int, course_code: str) -> bool:
        """添加选课记录"""
        query = f"""
            INSERT INTO {TABLES['enrollment']}
            (student_id, course_code, enroll_date, status)
            VALUES (?, ?, GETDATE(), 'active')
        """
        return self.execute_non_query(query, (student_id, course_code))
    
    def delete_enrollment(self, enroll_id: int) -> bool:
        """删除选课记录"""
        query = f"DELETE FROM {TABLES['enrollment']} WHERE enroll_id = ?"
        return self.execute_non_query(query, (enroll_id,))
    
    def get_system_stats(self) -> Dict:
        """获取系统统计信息"""
        stats = {}
        
        # 用户统计
        query = f"SELECT role, COUNT(*) FROM {TABLES['user']} GROUP BY role"
        results = self.execute_query(query)
        stats['users'] = {row[0]: row[1] for row in results}
        
        # 课程统计
        query = f"SELECT COUNT(*) FROM {TABLES['course']}"
        result = self.execute_query(query)
        stats['total_courses'] = result[0][0] if result else 0
        
        # 作业统计
        query = f"SELECT COUNT(*) FROM {TABLES['assignment']}"
        result = self.execute_query(query)
        stats['total_assignments'] = result[0][0] if result else 0
        
        # 提交统计
        query = f"SELECT COUNT(*) FROM {TABLES['submission']}"
        result = self.execute_query(query)
        stats['total_submissions'] = result[0][0] if result else 0
        
        # 成绩统计
        query = f"SELECT AVG(score) FROM {TABLES['grade']}"
        result = self.execute_query(query)
        stats['avg_score'] = float(result[0][0]) if result and result[0][0] else 0.0
        
        return stats
    
    def get_recent_logs(self, limit: int = 50) -> List[Dict]:
        """获取最近的系统日志"""
        query = f"""
            SELECT TOP {limit} log_id, user_id, action, description, created_at
            FROM {TABLES['systemlog']}
            ORDER BY created_at DESC
        """
        results = self.execute_query(query)
        logs = []
        for row in results:
            logs.append({
                'log_id': row[0],
                'user_id': row[1],
                'action': row[2],
                'details': row[3],
                'log_time': row[4]
            })
        return logs


# 全局数据库实例
db = Database()
