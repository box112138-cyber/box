"""
图形界面 - 教师窗口
学号: 3123004702
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from database import db
from config import TABLES
from datetime import datetime


class TeacherWindow:
    """教师主窗口类"""
    
    def __init__(self, user, logout_callback):
        self.user = user
        self.logout_callback = logout_callback
        
        self.window = tk.Toplevel()
        self.window.title(f"{self.user['real_name']} - 教师端")
        self.window.geometry("1000x650")
        
        # 居中显示
        self.center_window()
        
        # 创建界面
        self.create_widgets()
        
        # 加载数据
        self.load_courses()
        
        # 窗口关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self.logout)
    
    def center_window(self):
        """窗口居中"""
        self.window.update_idletasks()
        width = 1000
        height = 650
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """创建界面控件"""
        # 顶部信息栏
        top_frame = ttk.Frame(self.window, padding="10")
        top_frame.pack(fill=tk.X)
        
        # 用户信息
        user_label = ttk.Label(
            top_frame,
            text=f"当前用户: {self.user['real_name']} (教师) | ID: {self.user['user_id']}",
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
        self.create_courses_tab()
        self.create_assignments_tab()
        self.create_submissions_tab()
        self.create_grading_tab()
    
    def create_courses_tab(self):
        """创建课程标签页"""
        courses_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(courses_frame, text="📚 我的课程")
        
        # 工具栏
        toolbar = ttk.Frame(courses_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="我的课程列表", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        refresh_btn = ttk.Button(
            toolbar,
            text="🔄 刷新",
            command=self.load_courses
        )
        refresh_btn.pack(side=tk.RIGHT)
        
        # 课程列表
        list_frame = ttk.Frame(courses_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('course_code', 'course_name', 'credit', 'semester', 'description')
        self.courses_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.courses_tree.heading('course_code', text='课程代码')
        self.courses_tree.heading('course_name', text='课程名称')
        self.courses_tree.heading('credit', text='学分')
        self.courses_tree.heading('semester', text='学期')
        self.courses_tree.heading('description', text='描述')
        
        self.courses_tree.column('course_code', width=100)
        self.courses_tree.column('course_name', width=200)
        self.courses_tree.column('credit', width=60)
        self.courses_tree.column('semester', width=100)
        self.courses_tree.column('description', width=300)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.courses_tree.yview)
        self.courses_tree.configure(yscroll=scrollbar.set)
        
        self.courses_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_assignments_tab(self):
        """创建作业管理标签页"""
        assignments_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(assignments_frame, text="📝 作业管理")
        
        # 工具栏
        toolbar = ttk.Frame(assignments_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="作业管理", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        # 课程选择
        ttk.Label(toolbar, text="选择课程:").pack(side=tk.LEFT, padx=(20, 5))
        self.assign_course_combo = ttk.Combobox(toolbar, width=30, state='readonly')
        self.assign_course_combo.pack(side=tk.LEFT, padx=5)
        self.assign_course_combo.bind('<<ComboboxSelected>>', lambda e: self.load_course_assignments())
        
        create_btn = ttk.Button(
            toolbar,
            text="➕ 发布作业",
            command=self.create_assignment_dialog
        )
        create_btn.pack(side=tk.RIGHT, padx=5)
        
        # 作业列表
        list_frame = ttk.Frame(assignments_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('assign_id', 'title', 'due_date', 'max_score', 'submissions')
        self.assignments_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.assignments_tree.heading('assign_id', text='ID')
        self.assignments_tree.heading('title', text='作业标题')
        self.assignments_tree.heading('due_date', text='截止时间')
        self.assignments_tree.heading('max_score', text='满分')
        self.assignments_tree.heading('submissions', text='提交数')
        
        self.assignments_tree.column('assign_id', width=60)
        self.assignments_tree.column('title', width=300)
        self.assignments_tree.column('due_date', width=150)
        self.assignments_tree.column('max_score', width=80)
        self.assignments_tree.column('submissions', width=80)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.assignments_tree.yview)
        self.assignments_tree.configure(yscroll=scrollbar.set)
        
        self.assignments_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_submissions_tab(self):
        """创建提交管理标签页"""
        submissions_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(submissions_frame, text="📤 提交管理")
        
        # 工具栏
        toolbar = ttk.Frame(submissions_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="学生提交", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        # 课程选择
        ttk.Label(toolbar, text="选择课程:").pack(side=tk.LEFT, padx=(20, 5))
        self.sub_course_combo = ttk.Combobox(toolbar, width=30, state='readonly')
        self.sub_course_combo.pack(side=tk.LEFT, padx=5)
        self.sub_course_combo.bind('<<ComboboxSelected>>', lambda e: self.load_course_submissions())
        
        refresh_btn = ttk.Button(
            toolbar,
            text="🔄 刷新",
            command=self.load_course_submissions
        )
        refresh_btn.pack(side=tk.RIGHT)
        
        # 提交列表
        list_frame = ttk.Frame(submissions_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('submission_id', 'assignment', 'student', 'submit_time', 'status', 'score')
        self.submissions_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.submissions_tree.heading('submission_id', text='ID')
        self.submissions_tree.heading('assignment', text='作业标题')
        self.submissions_tree.heading('student', text='学生')
        self.submissions_tree.heading('submit_time', text='提交时间')
        self.submissions_tree.heading('status', text='状态')
        self.submissions_tree.heading('score', text='成绩')
        
        self.submissions_tree.column('submission_id', width=60)
        self.submissions_tree.column('assignment', width=250)
        self.submissions_tree.column('student', width=100)
        self.submissions_tree.column('submit_time', width=150)
        self.submissions_tree.column('status', width=100)
        self.submissions_tree.column('score', width=80)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.submissions_tree.yview)
        self.submissions_tree.configure(yscroll=scrollbar.set)
        
        self.submissions_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 双击查看内容
        self.submissions_tree.bind('<Double-1>', self.view_submission_content)
    
    def create_grading_tab(self):
        """创建批改标签页"""
        grading_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(grading_frame, text="✍️ 批改作业")
        
        # 工具栏
        toolbar = ttk.Frame(grading_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="待批改作业", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        # 课程选择
        ttk.Label(toolbar, text="选择课程:").pack(side=tk.LEFT, padx=(20, 5))
        self.grade_course_combo = ttk.Combobox(toolbar, width=30, state='readonly')
        self.grade_course_combo.pack(side=tk.LEFT, padx=5)
        self.grade_course_combo.bind('<<ComboboxSelected>>', lambda e: self.load_ungraded_submissions())
        
        refresh_btn = ttk.Button(
            toolbar,
            text="🔄 刷新",
            command=self.load_ungraded_submissions
        )
        refresh_btn.pack(side=tk.RIGHT)
        
        # 待批改列表
        list_frame = ttk.Frame(grading_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('submission_id', 'assignment', 'student', 'submit_time')
        self.grading_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        self.grading_tree.heading('submission_id', text='ID')
        self.grading_tree.heading('assignment', text='作业标题')
        self.grading_tree.heading('student', text='学生')
        self.grading_tree.heading('submit_time', text='提交时间')
        
        self.grading_tree.column('submission_id', width=60)
        self.grading_tree.column('assignment', width=300)
        self.grading_tree.column('student', width=120)
        self.grading_tree.column('submit_time', width=150)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.grading_tree.yview)
        self.grading_tree.configure(yscroll=scrollbar.set)
        
        self.grading_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 批改按钮
        grade_btn_frame = ttk.Frame(grading_frame)
        grade_btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        ttk.Button(
            grade_btn_frame,
            text="批改选中的作业",
            command=self.grade_submission_dialog
        ).pack()
    
    # ==================== 数据加载方法 ====================
    
    def load_courses(self):
        """加载课程列表"""
        # 清空现有数据
        for item in self.courses_tree.get_children():
            self.courses_tree.delete(item)
        
        # 加载课程
        courses = db.get_courses_by_teacher(self.user['user_id'])
        
        # 更新所有课程下拉框
        course_list = [f"{c['course_code']} - {c['course_name']}" for c in courses]
        self.assign_course_combo['values'] = course_list
        self.sub_course_combo['values'] = course_list
        self.grade_course_combo['values'] = course_list
        
        if course_list:
            self.assign_course_combo.current(0)
            self.sub_course_combo.current(0)
            self.grade_course_combo.current(0)
        
        # 填充数据
        for course in courses:
            self.courses_tree.insert('', tk.END, values=(
                course['course_code'],
                course['course_name'],
                course['credit'],
                course['semester'],
                course['description'] if course['description'] else ''
            ))
    
    def load_course_assignments(self):
        """加载课程作业"""
        # 清空现有数据
        for item in self.assignments_tree.get_children():
            self.assignments_tree.delete(item)
        
        # 获取选中的课程
        selection = self.assign_course_combo.get()
        if not selection:
            return
        
        course_code = selection.split(' - ')[0]
        
        # 加载作业
        assignments = db.get_assignments_by_course(course_code)
        
        # 填充数据
        for assign in assignments:
            # 统计提交数
            submissions = db.get_course_submissions(course_code)
            sub_count = sum(1 for s in submissions if s['assign_id'] == assign['assign_id'])
            
            self.assignments_tree.insert('', tk.END, values=(
                assign['assign_id'],
                assign['title'],
                assign['due_date'],
                assign['max_score'],
                sub_count
            ))
    
    def load_course_submissions(self):
        """加载课程提交"""
        # 清空现有数据
        for item in self.submissions_tree.get_children():
            self.submissions_tree.delete(item)
        
        # 获取选中的课程
        selection = self.sub_course_combo.get()
        if not selection:
            return
        
        course_code = selection.split(' - ')[0]
        
        # 加载提交
        submissions = db.get_course_submissions(course_code)
        
        # 填充数据
        status_map = {'submitted': '已提交', 'graded': '已批改', 'late': '逾期'}
        for sub in submissions:
            status = status_map.get(sub['status'], sub['status'])
            score = f"{sub['score']:.1f}" if sub['score'] is not None else "未批改"
            
            self.submissions_tree.insert('', tk.END, values=(
                sub['submission_id'],
                sub['assignment_title'],
                sub['student_name'],
                sub['submit_time'],
                status,
                score
            ))
    
    def load_ungraded_submissions(self):
        """加载待批改作业"""
        # 清空现有数据
        for item in self.grading_tree.get_children():
            self.grading_tree.delete(item)
        
        # 获取选中的课程
        selection = self.grade_course_combo.get()
        if not selection:
            return
        
        course_code = selection.split(' - ')[0]
        
        # 加载未批改的提交
        submissions = db.get_course_submissions(course_code)
        ungraded = [s for s in submissions if s['status'] == 'submitted']
        
        # 填充数据
        for sub in ungraded:
            self.grading_tree.insert('', tk.END, values=(
                sub['submission_id'],
                sub['assignment_title'],
                sub['student_name'],
                sub['submit_time']
            ))
    
    # ==================== 功能方法 ====================
    
    def create_assignment_dialog(self):
        """发布作业对话框"""
        # 获取选中的课程
        selection = self.assign_course_combo.get()
        if not selection:
            messagebox.showwarning("警告", "请先选择课程！")
            return
        
        course_code = selection.split(' - ')[0]
        course_name = selection.split(' - ')[1]
        
        # 创建对话框
        dialog = tk.Toplevel(self.window)
        dialog.title(f"发布作业 - {course_name}")
        dialog.geometry("600x500")
        dialog.transient(self.window)
        dialog.grab_set()
        
        # 居中
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 300
        y = (dialog.winfo_screenheight() // 2) - 250
        dialog.geometry(f'600x500+{x}+{y}')
        
        # 内容框架
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text=f"课程: {course_name}", font=('Arial', 12, 'bold')).pack(pady=(0, 15))
        
        # 作业标题
        title_frame = ttk.Frame(frame)
        title_frame.pack(fill=tk.X, pady=5)
        ttk.Label(title_frame, text="作业标题:", width=12).pack(side=tk.LEFT)
        title_entry = ttk.Entry(title_frame, width=40)
        title_entry.pack(side=tk.LEFT, padx=5)
        
        # 截止日期
        date_frame = ttk.Frame(frame)
        date_frame.pack(fill=tk.X, pady=5)
        ttk.Label(date_frame, text="截止日期:", width=12).pack(side=tk.LEFT)
        date_entry = ttk.Entry(date_frame, width=40)
        date_entry.pack(side=tk.LEFT, padx=5)
        date_entry.insert(0, "2026-01-31 23:59:59")
        
        # 满分
        score_frame = ttk.Frame(frame)
        score_frame.pack(fill=tk.X, pady=5)
        ttk.Label(score_frame, text="满分:", width=12).pack(side=tk.LEFT)
        score_entry = ttk.Entry(score_frame, width=40)
        score_entry.pack(side=tk.LEFT, padx=5)
        score_entry.insert(0, "100")
        
        # 描述
        ttk.Label(frame, text="作业描述:").pack(anchor=tk.W, pady=(10, 5))
        desc_text = scrolledtext.ScrolledText(frame, height=12, font=('Consolas', 10))
        desc_text.pack(fill=tk.BOTH, expand=True)
        
        # 按钮
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        
        def do_create():
            title = title_entry.get().strip()
            due_date = date_entry.get().strip()
            max_score = score_entry.get().strip()
            description = desc_text.get(1.0, tk.END).strip()
            
            if not title or not due_date:
                messagebox.showwarning("警告", "请填写完整信息！")
                return
            
            try:
                max_score = float(max_score)
            except ValueError:
                messagebox.showerror("错误", "满分必须是数字！")
                return
            
            # 获取下一个assign_id
            assign_id = db.get_next_id(TABLES['assignment'], 'assign_id')
            
            if db.create_assignment(assign_id, course_code, title, description, due_date, max_score):
                messagebox.showinfo("成功", "作业发布成功！")
                dialog.destroy()
                self.load_course_assignments()
            else:
                messagebox.showerror("错误", "作业发布失败！")
        
        ttk.Button(btn_frame, text="发布", command=do_create).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def view_submission_content(self, event):
        """查看提交内容"""
        selection = self.submissions_tree.selection()
        if not selection:
            return
        
        item = self.submissions_tree.item(selection[0])
        submission_id = item['values'][0]
        
        # 查询提交内容
        query = f"SELECT content, submit_time FROM {TABLES['submission']} WHERE submission_id = ?"
        result = db.execute_query(query, (submission_id,))
        
        if result:
            content = result[0][0]
            submit_time = result[0][1]
            
            # 创建查看窗口
            view_window = tk.Toplevel(self.window)
            view_window.title(f"查看提交 - ID: {submission_id}")
            view_window.geometry("600x500")
            
            # 居中
            view_window.update_idletasks()
            x = (view_window.winfo_screenwidth() // 2) - 300
            y = (view_window.winfo_screenheight() // 2) - 250
            view_window.geometry(f'600x500+{x}+{y}')
            
            frame = ttk.Frame(view_window, padding="15")
            frame.pack(fill=tk.BOTH, expand=True)
            
            ttk.Label(
                frame,
                text=f"提交时间: {submit_time}",
                font=('Arial', 10)
            ).pack(pady=(0, 10))
            
            content_text = scrolledtext.ScrolledText(
                frame,
                font=('Consolas', 10),
                state='normal'
            )
            content_text.pack(fill=tk.BOTH, expand=True)
            content_text.insert(1.0, content)
            content_text.config(state='disabled')
            
            ttk.Button(
                frame,
                text="关闭",
                command=view_window.destroy
            ).pack(pady=(10, 0))
    
    def grade_submission_dialog(self):
        """批改作业对话框"""
        selection = self.grading_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择要批改的作业！")
            return
        
        item = self.grading_tree.item(selection[0])
        submission_id = item['values'][0]
        assignment_title = item['values'][1]
        student_name = item['values'][2]
        
        # 查询提交内容
        query = f"SELECT content FROM {TABLES['submission']} WHERE submission_id = ?"
        result = db.execute_query(query, (submission_id,))
        
        if not result:
            messagebox.showerror("错误", "找不到提交内容！")
            return
        
        content = result[0][0]
        
        # 创建批改对话框
        dialog = tk.Toplevel(self.window)
        dialog.title(f"批改作业 - {student_name}")
        dialog.geometry("700x600")
        dialog.transient(self.window)
        dialog.grab_set()
        
        # 居中
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 350
        y = (dialog.winfo_screenheight() // 2) - 300
        dialog.geometry(f'700x600+{x}+{y}')
        
        # 内容框架
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # 信息
        info_frame = ttk.Frame(frame)
        info_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(
            info_frame,
            text=f"作业: {assignment_title}",
            font=('Arial', 11, 'bold')
        ).pack(anchor=tk.W)
        
        ttk.Label(
            info_frame,
            text=f"学生: {student_name}",
            font=('Arial', 10)
        ).pack(anchor=tk.W, pady=(5, 0))
        
        # 作业内容
        ttk.Label(frame, text="作业内容:").pack(anchor=tk.W)
        content_text = scrolledtext.ScrolledText(frame, height=15, font=('Consolas', 9))
        content_text.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        content_text.insert(1.0, content)
        content_text.config(state='disabled')
        
        # 成绩和反馈
        grade_frame = ttk.Frame(frame)
        grade_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(grade_frame, text="成绩 (0-100):", width=15).pack(side=tk.LEFT)
        score_entry = ttk.Entry(grade_frame, width=10)
        score_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Label(grade_frame, text="评语:", width=10).pack(side=tk.LEFT, padx=(20, 5))
        feedback_entry = ttk.Entry(grade_frame, width=40)
        feedback_entry.pack(side=tk.LEFT, padx=5)
        
        # 按钮
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X)
        
        def do_grade():
            score_str = score_entry.get().strip()
            feedback = feedback_entry.get().strip()
            
            if not score_str:
                messagebox.showwarning("警告", "请输入成绩！")
                return
            
            try:
                score = float(score_str)
                if score < 0 or score > 100:
                    raise ValueError()
            except ValueError:
                messagebox.showerror("错误", "成绩必须是0-100之间的数字！")
                return
            
            # 获取下一个grade_id
            grade_id = db.get_next_id(TABLES['grade'], 'grade_id')
            
            if db.grade_submission(grade_id, submission_id, score, self.user['user_id'], feedback):
                messagebox.showinfo("成功", "批改成功！")
                dialog.destroy()
                self.load_ungraded_submissions()
                self.load_course_submissions()
            else:
                messagebox.showerror("错误", "批改失败！")
        
        ttk.Button(btn_frame, text="提交批改", command=do_grade).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def logout(self):
        """退出登录"""
        if messagebox.askokcancel("确认", "确定要退出登录吗？"):
            self.window.destroy()
            self.logout_callback()
