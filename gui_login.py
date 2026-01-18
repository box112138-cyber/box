"""
图形界面 - 登录窗口
学号: 3123004702
"""

import tkinter as tk
from tkinter import ttk, messagebox
from database import db
from gui_student import StudentWindow
from gui_teacher import TeacherWindow
from gui_admin import AdminWindow
from config import APP_CONFIG


class LoginWindow:
    """登录窗口类"""
    
    def __init__(self):
        self.window = tk.Tk()
        self.window.title(f"{APP_CONFIG['title']} - 登录")
        self.window.geometry("450x350")
        self.window.resizable(False, False)
        
        # 居中显示
        self.center_window()
        
        # 设置样式
        self.setup_styles()
        
        # 创建界面
        self.create_widgets()
        
        # 连接数据库
        if not db.connect():
            messagebox.showerror("错误", "无法连接到数据库！")
            self.window.destroy()
            return
    
    def center_window(self):
        """窗口居中"""
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
    
    def setup_styles(self):
        """设置样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 配置按钮样式
        style.configure('TButton', padding=6, relief="flat", background="#4CAF50")
        style.map('TButton',
                  background=[('active', '#45a049')])
        
        # 配置标签样式
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), foreground='#2196F3')
        style.configure('Info.TLabel', font=('Arial', 9), foreground='#666')
    
    def create_widgets(self):
        """创建界面控件"""
        # 主框架
        main_frame = ttk.Frame(self.window, padding="30")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(
            main_frame,
            text=APP_CONFIG['title'],
            style='Title.TLabel'
        )
        title_label.pack(pady=(0, 5))
        
        # 版本和作者信息
        info_label = ttk.Label(
            main_frame,
            text=f"v{APP_CONFIG['version']} | {APP_CONFIG['author']} ({APP_CONFIG['student_id']})",
            style='Info.TLabel'
        )
        info_label.pack(pady=(0, 30))
        
        # 登录表单框架
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # 用户名
        username_frame = ttk.Frame(form_frame)
        username_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(username_frame, text="用户名:", width=10).pack(side=tk.LEFT)
        self.username_entry = ttk.Entry(username_frame, width=25, font=('Arial', 10))
        self.username_entry.pack(side=tk.LEFT, padx=(10, 0))
        self.username_entry.focus()
        
        # 密码
        password_frame = ttk.Frame(form_frame)
        password_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(password_frame, text="密码:", width=10).pack(side=tk.LEFT)
        self.password_entry = ttk.Entry(password_frame, width=25, show="●", font=('Arial', 10))
        self.password_entry.pack(side=tk.LEFT, padx=(10, 0))
        
        # 绑定回车键登录
        self.username_entry.bind('<Return>', lambda e: self.login())
        self.password_entry.bind('<Return>', lambda e: self.login())
        
        # 角色选择
        role_frame = ttk.Frame(form_frame)
        role_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(role_frame, text="角色:", width=10).pack(side=tk.LEFT)
        self.role_var = tk.StringVar(value="student")
        
        role_options_frame = ttk.Frame(role_frame)
        role_options_frame.pack(side=tk.LEFT, padx=(10, 0))
        
        ttk.Radiobutton(
            role_options_frame,
            text="学生",
            variable=self.role_var,
            value="student"
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            role_options_frame,
            text="教师",
            variable=self.role_var,
            value="teacher"
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Radiobutton(
            role_options_frame,
            text="管理员",
            variable=self.role_var,
            value="admin"
        ).pack(side=tk.LEFT, padx=5)
        
        # 按钮框架
        button_frame = ttk.Frame(form_frame)
        button_frame.pack(fill=tk.X, pady=30)
        
        # 登录按钮
        login_btn = ttk.Button(
            button_frame,
            text="登录",
            command=self.login,
            width=15
        )
        login_btn.pack(side=tk.LEFT, padx=10)
        
        # 退出按钮
        exit_btn = ttk.Button(
            button_frame,
            text="退出",
            command=self.exit_app,
            width=15
        )
        exit_btn.pack(side=tk.LEFT, padx=10)
        
        # 快速登录提示
        hint_frame = ttk.Frame(main_frame)
        hint_frame.pack(fill=tk.X, pady=(10, 0))
        
        hint_text = "提示: 学生账号 huangzhou/pass123 | 教师账号 teacher01/pass123 | 管理员账号 admin/admin123"
        ttk.Label(
            hint_frame,
            text=hint_text,
            font=('Arial', 8),
            foreground='#999'
        ).pack()
    
    def login(self):
        """登录处理"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showwarning("警告", "请输入用户名和密码！")
            return
        
        # 验证用户
        user = db.verify_user(username, password)
        
        if not user:
            messagebox.showerror("错误", "用户名或密码错误！")
            self.password_entry.delete(0, tk.END)
            return
        
        # 检查角色
        expected_role = self.role_var.get()
        if user['role'] != expected_role:
            messagebox.showerror("错误", f"该账号不是{self.get_role_name(expected_role)}角色！")
            return
        
        # 登录成功
        messagebox.showinfo("成功", f"欢迎，{user['real_name']}！")
        
        # 隐藏登录窗口
        self.window.withdraw()
        
        # 根据角色打开对应窗口
        if user['role'] == 'student':
            StudentWindow(user, self.on_logout)
        elif user['role'] == 'teacher':
            TeacherWindow(user, self.on_logout)
        elif user['role'] == 'admin':
            AdminWindow(user, self.on_logout)
        else:
            messagebox.showerror("错误", "未知的用户角色！")
            self.window.deiconify()
    
    def on_logout(self):
        """退出登录回调"""
        # 清空输入
        self.username_entry.delete(0, tk.END)
        self.password_entry.delete(0, tk.END)
        # 显示登录窗口
        self.window.deiconify()
    
    def get_role_name(self, role):
        """获取角色中文名"""
        role_map = {
            'student': '学生',
            'teacher': '教师',
            'admin': '管理员'
        }
        return role_map.get(role, role)
    
    def exit_app(self):
        """退出应用"""
        if messagebox.askokcancel("确认", "确定要退出系统吗？"):
            db.close()
            self.window.destroy()
    
    def run(self):
        """运行窗口"""
        self.window.protocol("WM_DELETE_WINDOW", self.exit_app)
        self.window.mainloop()


if __name__ == "__main__":
    app = LoginWindow()
    app.run()
