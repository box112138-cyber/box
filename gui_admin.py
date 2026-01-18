"""
图形界面 - 管理员窗口
学号: 3123004702
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from database import db
from config import TABLES
from datetime import datetime


class AdminWindow:
    """管理员主窗口类"""
    
    def __init__(self, user, logout_callback):
        self.user = user
        self.logout_callback = logout_callback
        
        self.window = tk.Toplevel()
        self.window.title(f"{self.user['real_name']} - 管理员端")
        self.window.geometry("1100x700")
        
        # 居中显示
        self.center_window()
        
        # 创建界面
        self.create_widgets()
        
        # 加载统计数据
        self.load_stats()
        
        # 窗口关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self.logout)
    
    def center_window(self):
        """窗口居中"""
        self.window.update_idletasks()
        width = 1100
        height = 700
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """创建界面控件"""
        # 顶部信息栏
        top_frame = ttk.Frame(self.window, padding="10")
        top_frame.pack(fill=tk.X)
        
        # 管理员信息
        user_label = ttk.Label(
            top_frame,
            text=f"🔑 管理员: {self.user['real_name']} | ID: {self.user['user_id']}",
            font=('Arial', 11, 'bold')
        )
        user_label.pack(side=tk.LEFT)
        
        # 退出按钮
        logout_btn = ttk.Button(
            top_frame,
            text="退出登录",
            command=self.logout
        )
        logout_btn.pack(side=tk.RIGHT)
        
        # 分隔线
        ttk.Separator(self.window, orient='horizontal').pack(fill=tk.X)
        
        # 主内容区域 - 使用Notebook（标签页）
        self.notebook = ttk.Notebook(self.window)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 创建各个标签页
        self.create_dashboard_tab()
        self.create_users_tab()
        self.create_courses_tab()
        self.create_enrollments_tab()
        self.create_logs_tab()
    
    def create_dashboard_tab(self):
        """创建仪表盘标签页"""
        dashboard_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(dashboard_frame, text="📊 系统概览")
        
        # 标题
        title_label = ttk.Label(
            dashboard_frame,
            text="系统统计数据",
            font=('Arial', 14, 'bold')
        )
        title_label.pack(pady=(0, 20))
        
        # 统计卡片容器
        stats_frame = ttk.Frame(dashboard_frame)
        stats_frame.pack(fill=tk.BOTH, expand=True)
        
        # 第一行统计
        row1 = ttk.Frame(stats_frame)
        row1.pack(fill=tk.X, pady=10)
        
        self.student_count_label = self.create_stat_card(row1, "学生总数", "0", "#2196F3", 0, 0)
        self.teacher_count_label = self.create_stat_card(row1, "教师总数", "0", "#4CAF50", 0, 1)
        self.admin_count_label = self.create_stat_card(row1, "管理员数", "0", "#FF9800", 0, 2)
        
        # 第二行统计
        row2 = ttk.Frame(stats_frame)
        row2.pack(fill=tk.X, pady=10)
        
        self.course_count_label = self.create_stat_card(row2, "课程总数", "0", "#9C27B0", 0, 0)
        self.assignment_count_label = self.create_stat_card(row2, "作业总数", "0", "#00BCD4", 0, 1)
        self.submission_count_label = self.create_stat_card(row2, "提交总数", "0", "#FF5722", 0, 2)
        
        # 第三行统计
        row3 = ttk.Frame(stats_frame)
        row3.pack(fill=tk.X, pady=10)
        
        self.avg_score_label = self.create_stat_card(row3, "平均成绩", "0.0", "#795548", 0, 0)
        
        # 刷新按钮
        refresh_frame = ttk.Frame(dashboard_frame)
        refresh_frame.pack(pady=20)
        
        refresh_btn = ttk.Button(
            refresh_frame,
            text="🔄 刷新统计",
            command=self.load_stats
        )
        refresh_btn.pack()
    
    def create_stat_card(self, parent, title, value, color, row, col):
        """创建统计卡片"""
        card = ttk.Frame(parent, relief=tk.RIDGE, borderwidth=2)
        card.grid(row=row, column=col, padx=10, pady=5, sticky='nsew')
        parent.columnconfigure(col, weight=1)
        
        # 标题
        title_label = ttk.Label(
            card,
            text=title,
            font=('Arial', 10),
            foreground='#666'
        )
        title_label.pack(pady=(10, 5))
        
        # 数值
        value_label = ttk.Label(
            card,
            text=value,
            font=('Arial', 24, 'bold'),
            foreground=color
        )
        value_label.pack(pady=(5, 10))
        
        return value_label
    
    def create_users_tab(self):
        """创建用户管理标签页"""
        users_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(users_frame, text="👥 用户管理")
        
        # 工具栏
        toolbar = ttk.Frame(users_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="用户管理", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        # 角色筛选
        ttk.Label(toolbar, text="角色:").pack(side=tk.LEFT, padx=(20, 5))
        self.user_role_filter = ttk.Combobox(
            toolbar,
            values=['全部', '学生', '教师', '管理员'],
            width=10,
            state='readonly'
        )
        self.user_role_filter.set('全部')
        self.user_role_filter.pack(side=tk.LEFT, padx=5)
        self.user_role_filter.bind('<<ComboboxSelected>>', lambda e: self.load_users())
        
        # 按钮
        refresh_btn = ttk.Button(toolbar, text="🔄 刷新", command=self.load_users)
        refresh_btn.pack(side=tk.RIGHT, padx=2)
        
        add_btn = ttk.Button(toolbar, text="➕ 添加用户", command=self.add_user_dialog)
        add_btn.pack(side=tk.RIGHT, padx=2)
        
        # 用户列表
        list_frame = ttk.Frame(users_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('user_id', 'username', 'role', 'real_name', 'email', 'created_at')
        self.users_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=18)
        
        self.users_tree.heading('user_id', text='用户ID')
        self.users_tree.heading('username', text='用户名')
        self.users_tree.heading('role', text='角色')
        self.users_tree.heading('real_name', text='真实姓名')
        self.users_tree.heading('email', text='邮箱')
        self.users_tree.heading('created_at', text='创建时间')
        
        self.users_tree.column('user_id', width=80)
        self.users_tree.column('username', width=120)
        self.users_tree.column('role', width=80)
        self.users_tree.column('real_name', width=120)
        self.users_tree.column('email', width=180)
        self.users_tree.column('created_at', width=150)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.users_tree.yview)
        self.users_tree.configure(yscroll=scrollbar.set)
        
        self.users_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 操作按钮
        action_frame = ttk.Frame(users_frame)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        edit_btn = ttk.Button(action_frame, text="✏️ 编辑", command=self.edit_user_dialog)
        edit_btn.pack(side=tk.LEFT, padx=5)
        
        reset_btn = ttk.Button(action_frame, text="🔑 重置密码", command=self.reset_user_password)
        reset_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = ttk.Button(action_frame, text="🗑️ 删除", command=self.delete_user)
        delete_btn.pack(side=tk.LEFT, padx=5)
    
    def create_courses_tab(self):
        """创建课程管理标签页"""
        courses_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(courses_frame, text="📚 课程管理")
        
        # 工具栏
        toolbar = ttk.Frame(courses_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="课程管理", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        refresh_btn = ttk.Button(toolbar, text="🔄 刷新", command=self.load_courses)
        refresh_btn.pack(side=tk.RIGHT, padx=2)
        
        add_btn = ttk.Button(toolbar, text="➕ 添加课程", command=self.add_course_dialog)
        add_btn.pack(side=tk.RIGHT, padx=2)
        
        # 课程列表
        list_frame = ttk.Frame(courses_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('course_code', 'course_name', 'teacher_name', 'credit', 'semester', 'description')
        self.courses_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=18)
        
        self.courses_tree.heading('course_code', text='课程代码')
        self.courses_tree.heading('course_name', text='课程名称')
        self.courses_tree.heading('teacher_name', text='授课教师')
        self.courses_tree.heading('credit', text='学分')
        self.courses_tree.heading('semester', text='学期')
        self.courses_tree.heading('description', text='描述')
        
        self.courses_tree.column('course_code', width=100)
        self.courses_tree.column('course_name', width=180)
        self.courses_tree.column('teacher_name', width=120)
        self.courses_tree.column('credit', width=60)
        self.courses_tree.column('semester', width=100)
        self.courses_tree.column('description', width=300)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.courses_tree.yview)
        self.courses_tree.configure(yscroll=scrollbar.set)
        
        self.courses_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 操作按钮
        action_frame = ttk.Frame(courses_frame)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        edit_btn = ttk.Button(action_frame, text="✏️ 编辑", command=self.edit_course_dialog)
        edit_btn.pack(side=tk.LEFT, padx=5)
        
        delete_btn = ttk.Button(action_frame, text="🗑️ 删除", command=self.delete_course)
        delete_btn.pack(side=tk.LEFT, padx=5)
    
    def create_enrollments_tab(self):
        """创建选课管理标签页"""
        enrollments_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(enrollments_frame, text="📝 选课管理")
        
        # 工具栏
        toolbar = ttk.Frame(enrollments_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="选课管理", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        refresh_btn = ttk.Button(toolbar, text="🔄 刷新", command=self.load_enrollments)
        refresh_btn.pack(side=tk.RIGHT, padx=2)
        
        add_btn = ttk.Button(toolbar, text="➕ 添加选课", command=self.add_enrollment_dialog)
        add_btn.pack(side=tk.RIGHT, padx=2)
        
        # 选课列表
        list_frame = ttk.Frame(enrollments_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('enroll_id', 'course_code', 'course_name', 'student_name', 'enroll_date', 'status')
        self.enrollments_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=18)
        
        self.enrollments_tree.heading('enroll_id', text='选课ID')
        self.enrollments_tree.heading('course_code', text='课程代码')
        self.enrollments_tree.heading('course_name', text='课程名称')
        self.enrollments_tree.heading('student_name', text='学生姓名')
        self.enrollments_tree.heading('enroll_date', text='选课时间')
        self.enrollments_tree.heading('status', text='状态')
        
        self.enrollments_tree.column('enroll_id', width=80)
        self.enrollments_tree.column('course_code', width=100)
        self.enrollments_tree.column('course_name', width=200)
        self.enrollments_tree.column('student_name', width=150)
        self.enrollments_tree.column('enroll_date', width=150)
        self.enrollments_tree.column('status', width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.enrollments_tree.yview)
        self.enrollments_tree.configure(yscroll=scrollbar.set)
        
        self.enrollments_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 操作按钮
        action_frame = ttk.Frame(enrollments_frame)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        delete_btn = ttk.Button(action_frame, text="🗑️ 删除选课", command=self.delete_enrollment)
        delete_btn.pack(side=tk.LEFT, padx=5)
    
    def create_logs_tab(self):
        """创建系统日志标签页"""
        logs_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(logs_frame, text="📋 系统日志")
        
        # 工具栏
        toolbar = ttk.Frame(logs_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="系统日志", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        refresh_btn = ttk.Button(toolbar, text="🔄 刷新", command=self.load_logs)
        refresh_btn.pack(side=tk.RIGHT)
        
        # 日志列表
        list_frame = ttk.Frame(logs_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('log_id', 'user_id', 'action', 'details', 'log_time')
        self.logs_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=20)
        
        self.logs_tree.heading('log_id', text='日志ID')
        self.logs_tree.heading('user_id', text='用户ID')
        self.logs_tree.heading('action', text='操作')
        self.logs_tree.heading('details', text='详情')
        self.logs_tree.heading('log_time', text='时间')
        
        self.logs_tree.column('log_id', width=80)
        self.logs_tree.column('user_id', width=80)
        self.logs_tree.column('action', width=150)
        self.logs_tree.column('details', width=400)
        self.logs_tree.column('log_time', width=150)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.logs_tree.yview)
        self.logs_tree.configure(yscroll=scrollbar.set)
        
        self.logs_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # ==================== 数据加载方法 ====================
    
    def load_stats(self):
        """加载统计数据"""
        stats = db.get_system_stats()
        
        # 更新用户统计
        self.student_count_label.config(text=str(stats['users'].get('student', 0)))
        self.teacher_count_label.config(text=str(stats['users'].get('teacher', 0)))
        self.admin_count_label.config(text=str(stats['users'].get('admin', 0)))
        
        # 更新其他统计
        self.course_count_label.config(text=str(stats['total_courses']))
        self.assignment_count_label.config(text=str(stats['total_assignments']))
        self.submission_count_label.config(text=str(stats['total_submissions']))
        self.avg_score_label.config(text=f"{stats['avg_score']:.2f}")
    
    def load_users(self):
        """加载用户列表"""
        # 清空列表
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
        
        # 获取筛选角色
        role_filter = self.user_role_filter.get()
        role_map = {'全部': None, '学生': 'student', '教师': 'teacher', '管理员': 'admin'}
        role = role_map.get(role_filter)
        
        # 加载数据
        users = db.get_all_users(role)
        for user in users:
            self.users_tree.insert('', 'end', values=(
                user['user_id'],
                user['username'],
                user['role'],
                user['real_name'],
                user['email'] or '',
                user['created_at'].strftime('%Y-%m-%d %H:%M:%S') if user['created_at'] else ''
            ))
    
    def load_courses(self):
        """加载课程列表"""
        # 清空列表
        for item in self.courses_tree.get_children():
            self.courses_tree.delete(item)
        
        # 加载数据
        courses = db.get_all_courses()
        for course in courses:
            self.courses_tree.insert('', 'end', values=(
                course['course_code'],
                course['course_name'],
                course['teacher_name'] or '未分配',
                course['credit'],
                course['semester'],
                course['description'] or ''
            ))
    
    def load_enrollments(self):
        """加载选课列表"""
        # 清空列表
        for item in self.enrollments_tree.get_children():
            self.enrollments_tree.delete(item)
        
        # 加载数据
        enrollments = db.get_all_enrollments()
        for enroll in enrollments:
            self.enrollments_tree.insert('', 'end', values=(
                enroll['enroll_id'],
                enroll['course_code'],
                enroll['course_name'],
                enroll['student_name'],
                enroll['enroll_date'].strftime('%Y-%m-%d %H:%M:%S') if enroll['enroll_date'] else '',
                enroll['status']
            ))
    
    def load_logs(self):
        """加载系统日志"""
        # 清空列表
        for item in self.logs_tree.get_children():
            self.logs_tree.delete(item)
        
        # 加载数据
        logs = db.get_recent_logs(100)
        for log in logs:
            self.logs_tree.insert('', 'end', values=(
                log['log_id'],
                log['user_id'] or '系统',
                log['action'],
                log['details'] or '',
                log['log_time'].strftime('%Y-%m-%d %H:%M:%S') if log['log_time'] else ''
            ))
    
    # ==================== 用户管理操作 ====================
    
    def add_user_dialog(self):
        """添加用户对话框"""
        dialog = tk.Toplevel(self.window)
        dialog.title("添加用户")
        dialog.geometry("450x400")
        dialog.transient(self.window)
        dialog.grab_set()
        
        # 表单
        form_frame = ttk.Frame(dialog, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # 用户ID
        ttk.Label(form_frame, text="用户ID:").grid(row=0, column=0, sticky=tk.W, pady=5)
        user_id_entry = ttk.Entry(form_frame, width=30)
        user_id_entry.grid(row=0, column=1, pady=5)
        next_id = db.get_next_id(TABLES['user'], 'user_id')
        user_id_entry.insert(0, str(next_id))
        
        # 用户名
        ttk.Label(form_frame, text="用户名:").grid(row=1, column=0, sticky=tk.W, pady=5)
        username_entry = ttk.Entry(form_frame, width=30)
        username_entry.grid(row=1, column=1, pady=5)
        
        # 密码
        ttk.Label(form_frame, text="密码:").grid(row=2, column=0, sticky=tk.W, pady=5)
        password_entry = ttk.Entry(form_frame, width=30, show="●")
        password_entry.grid(row=2, column=1, pady=5)
        
        # 角色
        ttk.Label(form_frame, text="角色:").grid(row=3, column=0, sticky=tk.W, pady=5)
        role_combo = ttk.Combobox(form_frame, width=28, state='readonly')
        role_combo['values'] = ('student', 'teacher', 'admin')
        role_combo.set('student')
        role_combo.grid(row=3, column=1, pady=5)
        
        # 真实姓名
        ttk.Label(form_frame, text="真实姓名:").grid(row=4, column=0, sticky=tk.W, pady=5)
        real_name_entry = ttk.Entry(form_frame, width=30)
        real_name_entry.grid(row=4, column=1, pady=5)
        
        # 邮箱
        ttk.Label(form_frame, text="邮箱:").grid(row=5, column=0, sticky=tk.W, pady=5)
        email_entry = ttk.Entry(form_frame, width=30)
        email_entry.grid(row=5, column=1, pady=5)
        
        # 按钮
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        def do_add():
            user_id = user_id_entry.get().strip()
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            role = role_combo.get()
            real_name = real_name_entry.get().strip()
            email = email_entry.get().strip()
            
            if not all([user_id, username, password, real_name]):
                messagebox.showwarning("警告", "请填写所有必填字段！")
                return
            
            try:
                user_id = int(user_id)
            except ValueError:
                messagebox.showerror("错误", "用户ID必须是数字！")
                return
            
            if db.create_user(user_id, username, password, role, real_name, email):
                messagebox.showinfo("成功", "用户添加成功！")
                dialog.destroy()
                self.load_users()
                self.load_stats()
            else:
                messagebox.showerror("错误", "用户添加失败！可能用户名或ID已存在。")
        
        ttk.Button(button_frame, text="确定", command=do_add, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=dialog.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def edit_user_dialog(self):
        """编辑用户对话框"""
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择一个用户！")
            return
        
        item = self.users_tree.item(selection[0])
        values = item['values']
        
        dialog = tk.Toplevel(self.window)
        dialog.title("编辑用户")
        dialog.geometry("450x350")
        dialog.transient(self.window)
        dialog.grab_set()
        
        # 表单
        form_frame = ttk.Frame(dialog, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # 用户ID（不可编辑）
        ttk.Label(form_frame, text="用户ID:").grid(row=0, column=0, sticky=tk.W, pady=5)
        id_label = ttk.Label(form_frame, text=str(values[0]), font=('Arial', 10, 'bold'))
        id_label.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # 用户名
        ttk.Label(form_frame, text="用户名:").grid(row=1, column=0, sticky=tk.W, pady=5)
        username_entry = ttk.Entry(form_frame, width=30)
        username_entry.insert(0, values[1])
        username_entry.grid(row=1, column=1, pady=5)
        
        # 角色
        ttk.Label(form_frame, text="角色:").grid(row=2, column=0, sticky=tk.W, pady=5)
        role_combo = ttk.Combobox(form_frame, width=28, state='readonly')
        role_combo['values'] = ('student', 'teacher', 'admin')
        role_combo.set(values[2])
        role_combo.grid(row=2, column=1, pady=5)
        
        # 真实姓名
        ttk.Label(form_frame, text="真实姓名:").grid(row=3, column=0, sticky=tk.W, pady=5)
        real_name_entry = ttk.Entry(form_frame, width=30)
        real_name_entry.insert(0, values[3])
        real_name_entry.grid(row=3, column=1, pady=5)
        
        # 邮箱
        ttk.Label(form_frame, text="邮箱:").grid(row=4, column=0, sticky=tk.W, pady=5)
        email_entry = ttk.Entry(form_frame, width=30)
        email_entry.insert(0, values[4])
        email_entry.grid(row=4, column=1, pady=5)
        
        # 按钮
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=5, column=0, columnspan=2, pady=20)
        
        def do_update():
            username = username_entry.get().strip()
            role = role_combo.get()
            real_name = real_name_entry.get().strip()
            email = email_entry.get().strip()
            
            if not all([username, real_name]):
                messagebox.showwarning("警告", "请填写所有必填字段！")
                return
            
            if db.update_user(values[0], username, role, real_name, email):
                messagebox.showinfo("成功", "用户信息更新成功！")
                dialog.destroy()
                self.load_users()
            else:
                messagebox.showerror("错误", "用户信息更新失败！")
        
        ttk.Button(button_frame, text="确定", command=do_update, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=dialog.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def reset_user_password(self):
        """重置用户密码"""
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择一个用户！")
            return
        
        item = self.users_tree.item(selection[0])
        values = item['values']
        
        dialog = tk.Toplevel(self.window)
        dialog.title("重置密码")
        dialog.geometry("400x200")
        dialog.transient(self.window)
        dialog.grab_set()
        
        form_frame = ttk.Frame(dialog, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(form_frame, text=f"为用户 {values[1]} 重置密码", font=('Arial', 10, 'bold')).pack(pady=10)
        
        ttk.Label(form_frame, text="新密码:").pack(pady=5)
        password_entry = ttk.Entry(form_frame, width=30, show="●")
        password_entry.pack(pady=5)
        
        button_frame = ttk.Frame(form_frame)
        button_frame.pack(pady=20)
        
        def do_reset():
            password = password_entry.get().strip()
            if not password:
                messagebox.showwarning("警告", "请输入新密码！")
                return
            
            if db.reset_password(values[0], password):
                messagebox.showinfo("成功", "密码重置成功！")
                dialog.destroy()
            else:
                messagebox.showerror("错误", "密码重置失败！")
        
        ttk.Button(button_frame, text="确定", command=do_reset, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=dialog.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def delete_user(self):
        """删除用户"""
        selection = self.users_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择一个用户！")
            return
        
        item = self.users_tree.item(selection[0])
        values = item['values']
        
        if messagebox.askyesno("确认", f"确定要删除用户 {values[1]} 吗？\n此操作不可恢复！"):
            if db.delete_user(values[0]):
                messagebox.showinfo("成功", "用户删除成功！")
                self.load_users()
                self.load_stats()
            else:
                messagebox.showerror("错误", "用户删除失败！可能存在关联数据。")
    
    # ==================== 课程管理操作 ====================
    
    def add_course_dialog(self):
        """添加课程对话框"""
        dialog = tk.Toplevel(self.window)
        dialog.title("添加课程")
        dialog.geometry("500x450")
        dialog.transient(self.window)
        dialog.grab_set()
        
        form_frame = ttk.Frame(dialog, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # 课程代码
        ttk.Label(form_frame, text="课程代码:").grid(row=0, column=0, sticky=tk.W, pady=5)
        code_entry = ttk.Entry(form_frame, width=30)
        code_entry.grid(row=0, column=1, pady=5)
        
        # 课程名称
        ttk.Label(form_frame, text="课程名称:").grid(row=1, column=0, sticky=tk.W, pady=5)
        name_entry = ttk.Entry(form_frame, width=30)
        name_entry.grid(row=1, column=1, pady=5)
        
        # 学分
        ttk.Label(form_frame, text="学分:").grid(row=2, column=0, sticky=tk.W, pady=5)
        credit_entry = ttk.Entry(form_frame, width=30)
        credit_entry.grid(row=2, column=1, pady=5)
        
        # 学期
        ttk.Label(form_frame, text="学期:").grid(row=3, column=0, sticky=tk.W, pady=5)
        semester_entry = ttk.Entry(form_frame, width=30)
        semester_entry.insert(0, "2024-2025 Spring")
        semester_entry.grid(row=3, column=1, pady=5)
        
        # 授课教师
        ttk.Label(form_frame, text="授课教师:").grid(row=4, column=0, sticky=tk.W, pady=5)
        teachers = db.get_all_users('teacher')
        teacher_combo = ttk.Combobox(form_frame, width=28, state='readonly')
        teacher_combo['values'] = [f"{t['user_id']}: {t['real_name']}" for t in teachers]
        if teachers:
            teacher_combo.current(0)
        teacher_combo.grid(row=4, column=1, pady=5)
        
        # 描述
        ttk.Label(form_frame, text="描述:").grid(row=5, column=0, sticky=tk.NW, pady=5)
        desc_text = scrolledtext.ScrolledText(form_frame, width=30, height=6)
        desc_text.grid(row=5, column=1, pady=5)
        
        # 按钮
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        def do_add():
            code = code_entry.get().strip()
            name = name_entry.get().strip()
            credit = credit_entry.get().strip()
            semester = semester_entry.get().strip()
            desc = desc_text.get('1.0', tk.END).strip()
            teacher_str = teacher_combo.get()
            
            if not all([code, name, credit, semester]):
                messagebox.showwarning("警告", "请填写所有必填字段！")
                return
            
            try:
                credit = int(credit)
                teacher_id = int(teacher_str.split(':')[0])
            except (ValueError, IndexError):
                messagebox.showerror("错误", "请检查学分和教师信息！")
                return
            
            if db.create_course(code, name, desc, credit, semester, teacher_id):
                messagebox.showinfo("成功", "课程添加成功！")
                dialog.destroy()
                self.load_courses()
                self.load_stats()
            else:
                messagebox.showerror("错误", "课程添加失败！可能课程代码已存在。")
        
        ttk.Button(button_frame, text="确定", command=do_add, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=dialog.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def edit_course_dialog(self):
        """编辑课程对话框"""
        selection = self.courses_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择一个课程！")
            return
        
        item = self.courses_tree.item(selection[0])
        values = item['values']
        
        # 获取完整课程信息
        courses = db.get_all_courses()
        course_data = next((c for c in courses if c['course_code'] == values[0]), None)
        if not course_data:
            messagebox.showerror("错误", "无法获取课程信息！")
            return
        
        dialog = tk.Toplevel(self.window)
        dialog.title("编辑课程")
        dialog.geometry("500x450")
        dialog.transient(self.window)
        dialog.grab_set()
        
        form_frame = ttk.Frame(dialog, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # 课程代码（不可编辑）
        ttk.Label(form_frame, text="课程代码:").grid(row=0, column=0, sticky=tk.W, pady=5)
        code_label = ttk.Label(form_frame, text=values[0], font=('Arial', 10, 'bold'))
        code_label.grid(row=0, column=1, sticky=tk.W, pady=5)
        
        # 课程名称
        ttk.Label(form_frame, text="课程名称:").grid(row=1, column=0, sticky=tk.W, pady=5)
        name_entry = ttk.Entry(form_frame, width=30)
        name_entry.insert(0, values[1])
        name_entry.grid(row=1, column=1, pady=5)
        
        # 学分
        ttk.Label(form_frame, text="学分:").grid(row=2, column=0, sticky=tk.W, pady=5)
        credit_entry = ttk.Entry(form_frame, width=30)
        credit_entry.insert(0, values[3])
        credit_entry.grid(row=2, column=1, pady=5)
        
        # 学期
        ttk.Label(form_frame, text="学期:").grid(row=3, column=0, sticky=tk.W, pady=5)
        semester_entry = ttk.Entry(form_frame, width=30)
        semester_entry.insert(0, values[4])
        semester_entry.grid(row=3, column=1, pady=5)
        
        # 授课教师
        ttk.Label(form_frame, text="授课教师:").grid(row=4, column=0, sticky=tk.W, pady=5)
        teachers = db.get_all_users('teacher')
        teacher_combo = ttk.Combobox(form_frame, width=28, state='readonly')
        teacher_combo['values'] = [f"{t['user_id']}: {t['real_name']}" for t in teachers]
        # 设置当前教师
        current_idx = next((i for i, t in enumerate(teachers) if t['user_id'] == course_data['teacher_id']), 0)
        teacher_combo.current(current_idx)
        teacher_combo.grid(row=4, column=1, pady=5)
        
        # 描述
        ttk.Label(form_frame, text="描述:").grid(row=5, column=0, sticky=tk.NW, pady=5)
        desc_text = scrolledtext.ScrolledText(form_frame, width=30, height=6)
        desc_text.insert('1.0', values[5])
        desc_text.grid(row=5, column=1, pady=5)
        
        # 按钮
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        def do_update():
            name = name_entry.get().strip()
            credit = credit_entry.get().strip()
            semester = semester_entry.get().strip()
            desc = desc_text.get('1.0', tk.END).strip()
            teacher_str = teacher_combo.get()
            
            if not all([name, credit, semester]):
                messagebox.showwarning("警告", "请填写所有必填字段！")
                return
            
            try:
                credit = int(credit)
                teacher_id = int(teacher_str.split(':')[0])
            except (ValueError, IndexError):
                messagebox.showerror("错误", "请检查学分和教师信息！")
                return
            
            if db.update_course(values[0], name, desc, credit, semester, teacher_id):
                messagebox.showinfo("成功", "课程信息更新成功！")
                dialog.destroy()
                self.load_courses()
            else:
                messagebox.showerror("错误", "课程信息更新失败！")
        
        ttk.Button(button_frame, text="确定", command=do_update, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=dialog.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def delete_course(self):
        """删除课程"""
        selection = self.courses_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择一个课程！")
            return
        
        item = self.courses_tree.item(selection[0])
        values = item['values']
        
        if messagebox.askyesno("确认", f"确定要删除课程 {values[1]} 吗？\n此操作不可恢复！"):
            if db.delete_course(values[0]):
                messagebox.showinfo("成功", "课程删除成功！")
                self.load_courses()
                self.load_stats()
            else:
                messagebox.showerror("错误", "课程删除失败！可能存在关联数据。")
    
    # ==================== 选课管理操作 ====================
    
    def add_enrollment_dialog(self):
        """添加选课对话框"""
        dialog = tk.Toplevel(self.window)
        dialog.title("添加选课")
        dialog.geometry("450x200")
        dialog.transient(self.window)
        dialog.grab_set()
        
        form_frame = ttk.Frame(dialog, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # 学生
        ttk.Label(form_frame, text="学生:").grid(row=0, column=0, sticky=tk.W, pady=5)
        students = db.get_all_users('student')
        student_combo = ttk.Combobox(form_frame, width=28, state='readonly')
        student_combo['values'] = [f"{s['user_id']}: {s['real_name']}" for s in students]
        if students:
            student_combo.current(0)
        student_combo.grid(row=0, column=1, pady=5)
        
        # 课程
        ttk.Label(form_frame, text="课程:").grid(row=1, column=0, sticky=tk.W, pady=5)
        courses = db.get_all_courses()
        course_combo = ttk.Combobox(form_frame, width=28, state='readonly')
        course_combo['values'] = [f"{c['course_code']}: {c['course_name']}" for c in courses]
        if courses:
            course_combo.current(0)
        course_combo.grid(row=1, column=1, pady=5)
        
        # 按钮
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=2, column=0, columnspan=2, pady=20)
        
        def do_add():
            student_str = student_combo.get()
            course_str = course_combo.get()
            
            if not all([student_str, course_str]):
                messagebox.showwarning("警告", "请选择学生和课程！")
                return
            
            try:
                student_id = int(student_str.split(':')[0])
                course_code = course_str.split(':')[0]
            except (ValueError, IndexError):
                messagebox.showerror("错误", "数据格式错误！")
                return
            
            if db.create_enrollment(0, student_id, course_code):  # enroll_id参数不再使用，传入0即可
                messagebox.showinfo("成功", "选课添加成功！")
                dialog.destroy()
                self.load_enrollments()
            else:
                messagebox.showerror("错误", "选课添加失败！可能已存在相同记录。")
        
        ttk.Button(button_frame, text="确定", command=do_add, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="取消", command=dialog.destroy, width=15).pack(side=tk.LEFT, padx=5)
    
    def delete_enrollment(self):
        """删除选课记录"""
        selection = self.enrollments_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择一条选课记录！")
            return
        
        item = self.enrollments_tree.item(selection[0])
        values = item['values']
        
        if messagebox.askyesno("确认", f"确定要删除该选课记录吗？\n学生: {values[3]}\n课程: {values[2]}"):
            if db.delete_enrollment(values[0]):
                messagebox.showinfo("成功", "选课记录删除成功！")
                self.load_enrollments()
            else:
                messagebox.showerror("错误", "选课记录删除失败！")
    
    def logout(self):
        """退出登录"""
        self.window.destroy()
        self.logout_callback()


if __name__ == "__main__":
    # 测试代码
    pass
