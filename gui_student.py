"""
图形界面 - 学生窗口
学号: 3123004702
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from database import db
from config import TABLES
from datetime import datetime


class StudentWindow:
    """学生主窗口类"""
    
    def __init__(self, user, logout_callback):
        self.user = user
        self.logout_callback = logout_callback
        
        self.window = tk.Toplevel()
        self.window.title(f"{self.user['real_name']} - 学生端")
        self.window.geometry("900x600")
        
        # 居中显示
        self.center_window()
        
        # 创建界面
        self.create_widgets()
        
        # 加载数据
        self.load_dashboard()
        
        # 窗口关闭事件
        self.window.protocol("WM_DELETE_WINDOW", self.logout)
    
    def center_window(self):
        """窗口居中"""
        self.window.update_idletasks()
        width = 900
        height = 600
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
            text=f"当前用户: {self.user['real_name']} (学生) | ID: {self.user['user_id']}",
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
        self.create_courses_tab()
        self.create_assignments_tab()
        self.create_submissions_tab()
        self.create_grades_tab()
    
    def create_dashboard_tab(self):
        """创建仪表盘标签页"""
        dashboard_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(dashboard_frame, text="📊 仪表盘")
        
        # 标题
        title_label = ttk.Label(
            dashboard_frame,
            text="个人统计信息",
            font=('Arial', 14, 'bold')
        )
        title_label.pack(pady=(0, 20))
        
        # 统计卡片框架
        stats_frame = ttk.Frame(dashboard_frame)
        stats_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建统计卡片
        self.course_count_label = self.create_stat_card(
            stats_frame, "已选课程", "0 门", "#2196F3", 0, 0
        )
        self.submission_count_label = self.create_stat_card(
            stats_frame, "已提交作业", "0 次", "#4CAF50", 0, 1
        )
        self.avg_score_label = self.create_stat_card(
            stats_frame, "平均成绩", "0.0 分", "#FF9800", 0, 2
        )
        
        # 最近活动
        activity_frame = ttk.LabelFrame(dashboard_frame, text="最近活动", padding="10")
        activity_frame.pack(fill=tk.BOTH, expand=True, pady=(20, 0))
        
        self.activity_text = scrolledtext.ScrolledText(
            activity_frame,
            height=10,
            font=('Consolas', 9),
            state='disabled'
        )
        self.activity_text.pack(fill=tk.BOTH, expand=True)
    
    def create_stat_card(self, parent, title, value, color, row, col):
        """创建统计卡片"""
        card = ttk.Frame(parent, relief='raised', borderwidth=2)
        card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
        
        parent.columnconfigure(col, weight=1)
        parent.rowconfigure(row, weight=1)
        
        # 标题
        title_label = ttk.Label(
            card,
            text=title,
            font=('Arial', 10),
            foreground='#666'
        )
        title_label.pack(pady=(20, 5))
        
        # 数值
        value_label = ttk.Label(
            card,
            text=value,
            font=('Arial', 24, 'bold'),
            foreground=color
        )
        value_label.pack(pady=(5, 20))
        
        return value_label
    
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
        
        # 创建Treeview
        columns = ('course_code', 'course_name', 'teacher', 'credit', 'semester')
        self.courses_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        # 设置列标题
        self.courses_tree.heading('course_code', text='课程代码')
        self.courses_tree.heading('course_name', text='课程名称')
        self.courses_tree.heading('teacher', text='授课教师')
        self.courses_tree.heading('credit', text='学分')
        self.courses_tree.heading('semester', text='学期')
        
        # 设置列宽
        self.courses_tree.column('course_code', width=100)
        self.courses_tree.column('course_name', width=200)
        self.courses_tree.column('teacher', width=100)
        self.courses_tree.column('credit', width=80)
        self.courses_tree.column('semester', width=100)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.courses_tree.yview)
        self.courses_tree.configure(yscroll=scrollbar.set)
        
        self.courses_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_assignments_tab(self):
        """创建作业标签页"""
        assignments_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(assignments_frame, text="📝 作业列表")
        
        # 工具栏
        toolbar = ttk.Frame(assignments_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="课程作业", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        # 课程选择
        ttk.Label(toolbar, text="选择课程:").pack(side=tk.LEFT, padx=(20, 5))
        self.course_combo = ttk.Combobox(toolbar, width=30, state='readonly')
        self.course_combo.pack(side=tk.LEFT, padx=5)
        self.course_combo.bind('<<ComboboxSelected>>', lambda e: self.load_assignments())
        
        submit_btn = ttk.Button(
            toolbar,
            text="✏️ 提交作业",
            command=self.submit_assignment_dialog
        )
        submit_btn.pack(side=tk.RIGHT, padx=5)
        
        # 作业列表
        list_frame = ttk.Frame(assignments_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('assign_id', 'title', 'due_date', 'max_score', 'status')
        self.assignments_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.assignments_tree.heading('assign_id', text='ID')
        self.assignments_tree.heading('title', text='作业标题')
        self.assignments_tree.heading('due_date', text='截止时间')
        self.assignments_tree.heading('max_score', text='满分')
        self.assignments_tree.heading('status', text='状态')
        
        self.assignments_tree.column('assign_id', width=60)
        self.assignments_tree.column('title', width=300)
        self.assignments_tree.column('due_date', width=150)
        self.assignments_tree.column('max_score', width=80)
        self.assignments_tree.column('status', width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.assignments_tree.yview)
        self.assignments_tree.configure(yscroll=scrollbar.set)
        
        self.assignments_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 双击查看详情
        self.assignments_tree.bind('<Double-1>', self.view_assignment_detail)
    
    def create_submissions_tab(self):
        """创建提交记录标签页"""
        submissions_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(submissions_frame, text="📤 提交记录")
        
        # 工具栏
        toolbar = ttk.Frame(submissions_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="我的提交记录", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        refresh_btn = ttk.Button(
            toolbar,
            text="🔄 刷新",
            command=self.load_submissions
        )
        refresh_btn.pack(side=tk.RIGHT)
        
        # 提交列表
        list_frame = ttk.Frame(submissions_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('submission_id', 'assignment', 'submit_time', 'status', 'score')
        self.submissions_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.submissions_tree.heading('submission_id', text='ID')
        self.submissions_tree.heading('assignment', text='作业标题')
        self.submissions_tree.heading('submit_time', text='提交时间')
        self.submissions_tree.heading('status', text='状态')
        self.submissions_tree.heading('score', text='成绩')
        
        self.submissions_tree.column('submission_id', width=60)
        self.submissions_tree.column('assignment', width=300)
        self.submissions_tree.column('submit_time', width=150)
        self.submissions_tree.column('status', width=100)
        self.submissions_tree.column('score', width=100)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.submissions_tree.yview)
        self.submissions_tree.configure(yscroll=scrollbar.set)
        
        self.submissions_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_grades_tab(self):
        """创建成绩标签页"""
        grades_frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(grades_frame, text="📊 我的成绩")
        
        # 工具栏
        toolbar = ttk.Frame(grades_frame)
        toolbar.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(toolbar, text="成绩查询", font=('Arial', 12, 'bold')).pack(side=tk.LEFT)
        
        refresh_btn = ttk.Button(
            toolbar,
            text="🔄 刷新",
            command=self.load_grades
        )
        refresh_btn.pack(side=tk.RIGHT)
        
        # 成绩列表
        list_frame = ttk.Frame(grades_frame)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        columns = ('assignment', 'score', 'feedback', 'graded_at')
        self.grades_tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=15)
        
        self.grades_tree.heading('assignment', text='作业标题')
        self.grades_tree.heading('score', text='成绩')
        self.grades_tree.heading('feedback', text='教师反馈')
        self.grades_tree.heading('graded_at', text='批改时间')
        
        self.grades_tree.column('assignment', width=250)
        self.grades_tree.column('score', width=100)
        self.grades_tree.column('feedback', width=300)
        self.grades_tree.column('graded_at', width=150)
        
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.grades_tree.yview)
        self.grades_tree.configure(yscroll=scrollbar.set)
        
        self.grades_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    
    # ==================== 数据加载方法 ====================
    
    def load_dashboard(self):
        """加载仪表盘数据"""
        stats = db.get_student_stats(self.user['user_id'])
        
        self.course_count_label.config(text=f"{stats['course_count']} 门")
        self.submission_count_label.config(text=f"{stats['submission_count']} 次")
        self.avg_score_label.config(text=f"{stats['avg_score']:.1f} 分")
        
        # 加载最近活动
        self.activity_text.config(state='normal')
        self.activity_text.delete(1.0, tk.END)
        
        submissions = db.get_student_submissions(self.user['user_id'])
        if submissions:
            self.activity_text.insert(tk.END, "最近提交的作业:\n\n")
            for sub in submissions[:5]:  # 只显示最近5条
                status_map = {'submitted': '已提交', 'graded': '已批改', 'late': '逾期'}
                status = status_map.get(sub['status'], sub['status'])
                score = f"{sub['score']:.1f}分" if sub['score'] else "未批改"
                self.activity_text.insert(
                    tk.END,
                    f"• {sub['assignment_title']}\n"
                    f"  提交时间: {sub['submit_time']} | 状态: {status} | 成绩: {score}\n\n"
                )
        else:
            self.activity_text.insert(tk.END, "暂无活动记录")
        
        self.activity_text.config(state='disabled')
    
    def load_courses(self):
        """加载课程列表"""
        # 清空现有数据
        for item in self.courses_tree.get_children():
            self.courses_tree.delete(item)
        
        # 加载课程
        courses = db.get_enrolled_courses(self.user['user_id'])
        
        # 更新课程下拉框
        course_list = [f"{c['course_code']} - {c['course_name']}" for c in courses]
        self.course_combo['values'] = course_list
        if course_list:
            self.course_combo.current(0)
        
        # 填充数据
        for course in courses:
            self.courses_tree.insert('', tk.END, values=(
                course['course_code'],
                course['course_name'],
                course['teacher_name'],
                course['credit'],
                course['semester']
            ))
    
    def load_assignments(self):
        """加载作业列表"""
        # 清空现有数据
        for item in self.assignments_tree.get_children():
            self.assignments_tree.delete(item)
        
        # 获取选中的课程
        selection = self.course_combo.get()
        if not selection:
            return
        
        course_code = selection.split(' - ')[0]
        
        # 加载作业
        assignments = db.get_assignments_by_course(course_code)
        
        # 填充数据
        for assign in assignments:
            # 检查是否已提交
            submissions = db.get_student_submissions(self.user['user_id'], course_code)
            submitted = any(s['assign_id'] == assign['assign_id'] for s in submissions)
            status = "✓ 已提交" if submitted else "○ 未提交"
            
            self.assignments_tree.insert('', tk.END, values=(
                assign['assign_id'],
                assign['title'],
                assign['due_date'],
                assign['max_score'],
                status
            ))
    
    def load_submissions(self):
        """加载提交记录"""
        # 清空现有数据
        for item in self.submissions_tree.get_children():
            self.submissions_tree.delete(item)
        
        # 加载提交记录
        submissions = db.get_student_submissions(self.user['user_id'])
        
        # 填充数据
        status_map = {'submitted': '已提交', 'graded': '已批改', 'late': '逾期提交'}
        for sub in submissions:
            status = status_map.get(sub['status'], sub['status'])
            score = f"{sub['score']:.1f}" if sub['score'] is not None else "未批改"
            
            self.submissions_tree.insert('', tk.END, values=(
                sub['submission_id'],
                sub['assignment_title'],
                sub['submit_time'],
                status,
                score
            ))
    
    def load_grades(self):
        """加载成绩"""
        # 清空现有数据
        for item in self.grades_tree.get_children():
            self.grades_tree.delete(item)
        
        # 加载成绩
        submissions = db.get_student_submissions(self.user['user_id'])
        graded = [s for s in submissions if s['score'] is not None]
        
        # 填充数据
        for sub in graded:
            feedback = sub['feedback'] if sub['feedback'] else "无"
            
            self.grades_tree.insert('', tk.END, values=(
                sub['assignment_title'],
                f"{sub['score']:.1f}",
                feedback,
                str(sub['submit_time'])[:19]
            ))
    
    # ==================== 功能方法 ====================
    
    def view_assignment_detail(self, event):
        """查看作业详情"""
        selection = self.assignments_tree.selection()
        if not selection:
            return
        
        item = self.assignments_tree.item(selection[0])
        assign_id = item['values'][0]
        
        # 获取作业详情
        course_code = self.course_combo.get().split(' - ')[0]
        assignments = db.get_assignments_by_course(course_code)
        assignment = next((a for a in assignments if a['assign_id'] == assign_id), None)
        
        if assignment:
            detail_text = f"""作业详情

作业ID: {assignment['assign_id']}
标题: {assignment['title']}
描述: {assignment['description']}
截止时间: {assignment['due_date']}
满分: {assignment['max_score']}
"""
            messagebox.showinfo("作业详情", detail_text)
    
    def submit_assignment_dialog(self):
        """提交作业对话框"""
        selection = self.assignments_tree.selection()
        if not selection:
            messagebox.showwarning("警告", "请先选择要提交的作业！")
            return
        
        item = self.assignments_tree.item(selection[0])
        assign_id = item['values'][0]
        title = item['values'][1]
        
        # 创建提交对话框
        dialog = tk.Toplevel(self.window)
        dialog.title(f"提交作业 - {title}")
        dialog.geometry("500x400")
        dialog.transient(self.window)
        dialog.grab_set()
        
        # 居中
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - 250
        y = (dialog.winfo_screenheight() // 2) - 200
        dialog.geometry(f'500x400+{x}+{y}')
        
        # 内容框架
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text=f"作业: {title}", font=('Arial', 12, 'bold')).pack(pady=(0, 10))
        
        ttk.Label(frame, text="作业内容:").pack(anchor=tk.W)
        
        content_text = scrolledtext.ScrolledText(frame, height=15, font=('Consolas', 10))
        content_text.pack(fill=tk.BOTH, expand=True, pady=(5, 10))
        
        # 按钮
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X)
        
        def do_submit():
            content = content_text.get(1.0, tk.END).strip()
            if not content:
                messagebox.showwarning("警告", "作业内容不能为空！")
                return
            
            # 获取下一个submission_id
            submission_id = db.get_next_id(TABLES['submission'], 'submission_id')
            
            if db.submit_assignment(submission_id, assign_id, self.user['user_id'], content):
                messagebox.showinfo("成功", "作业提交成功！")
                dialog.destroy()
                self.load_assignments()
                self.load_submissions()
                self.load_dashboard()
            else:
                messagebox.showerror("错误", "作业提交失败！")
        
        ttk.Button(btn_frame, text="提交", command=do_submit).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def logout(self):
        """退出登录"""
        if messagebox.askokcancel("确认", "确定要退出登录吗？"):
            self.window.destroy()
            self.logout_callback()
