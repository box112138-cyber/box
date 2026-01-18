"""
在线作业系统 - 主程序入口
学号: 3123004702
作者: 黄舟
"""

import os
import sys
from datetime import datetime
from database import db
from config import APP_CONFIG


class OnlineHomeworkSystem:
    """在线作业系统主类"""
    
    def __init__(self):
        self.current_user = None
        self.running = True
    
    def start(self):
        """启动系统"""
        self.clear_screen()
        self.print_header()
        
        # 连接数据库
        if not db.connect():
            print("\n无法连接到数据库，程序退出")
            return
        
        try:
            # 登录
            if self.login():
                # 根据用户角色进入不同界面
                if self.current_user['role'] == 'student':
                    self.student_menu()
                elif self.current_user['role'] == 'teacher':
                    self.teacher_menu()
                elif self.current_user['role'] == 'admin':
                    self.admin_menu()
            else:
                print("\n登录失败，程序退出")
        
        finally:
            db.close()
    
    def print_header(self):
        """打印系统头部信息"""
        print("=" * 60)
        print(f"  {APP_CONFIG['title']} v{APP_CONFIG['version']}")
        print(f"  作者: {APP_CONFIG['author']} (学号: {APP_CONFIG['student_id']})")
        print("=" * 60)
    
    def clear_screen(self):
        """清屏"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def login(self) -> bool:
        """用户登录"""
        print("\n【用户登录】")
        print("-" * 40)
        
        max_attempts = 3
        for attempt in range(max_attempts):
            username = input("用户名: ").strip()
            password = input("密码: ").strip()
            
            if not username or not password:
                print("✗ 用户名和密码不能为空")
                continue
            
            user = db.verify_user(username, password)
            if user:
                self.current_user = user
                print(f"\n✓ 登录成功！欢迎，{user['real_name']} ({user['role']})")
                input("\n按Enter继续...")
                return True
            else:
                remaining = max_attempts - attempt - 1
                if remaining > 0:
                    print(f"✗ 用户名或密码错误，还有 {remaining} 次机会")
                else:
                    print("✗ 登录失败次数过多")
        
        return False
    
    def student_menu(self):
        """学生主菜单"""
        while self.running:
            self.clear_screen()
            self.print_header()
            print(f"\n当前用户: {self.current_user['real_name']} (学生)")
            print("-" * 60)
            
            # 显示统计信息
            stats = db.get_student_stats(self.current_user['user_id'])
            print(f"📚 已选课程: {stats['course_count']} 门")
            print(f"📝 已提交作业: {stats['submission_count']} 次")
            print(f"📊 平均成绩: {stats['avg_score']:.2f} 分")
            
            print("\n【学生功能菜单】")
            print("-" * 60)
            print("1. 查看我的课程")
            print("2. 查看作业列表")
            print("3. 提交作业")
            print("4. 查看我的提交记录")
            print("5. 查看成绩")
            print("0. 退出系统")
            print("-" * 60)
            
            choice = input("\n请选择功能 [0-5]: ").strip()
            
            if choice == '1':
                self.view_my_courses()
            elif choice == '2':
                self.view_assignments()
            elif choice == '3':
                self.submit_assignment()
            elif choice == '4':
                self.view_my_submissions()
            elif choice == '5':
                self.view_my_grades()
            elif choice == '0':
                if self.confirm_exit():
                    self.running = False
            else:
                print("✗ 无效选择")
                input("\n按Enter继续...")
    
    def teacher_menu(self):
        """教师主菜单"""
        while self.running:
            self.clear_screen()
            self.print_header()
            print(f"\n当前用户: {self.current_user['real_name']} (教师)")
            print("\n【教师功能菜单】")
            print("-" * 60)
            print("1. 查看我的课程")
            print("2. 发布作业")
            print("3. 查看作业提交")
            print("4. 批改作业")
            print("5. 查看统计信息")
            print("0. 退出系统")
            print("-" * 60)
            
            choice = input("\n请选择功能 [0-5]: ").strip()
            
            if choice == '1':
                self.view_teacher_courses()
            elif choice == '2':
                self.create_assignment()
            elif choice == '3':
                self.view_course_submissions()
            elif choice == '4':
                self.grade_assignment()
            elif choice == '5':
                self.view_teacher_stats()
            elif choice == '0':
                if self.confirm_exit():
                    self.running = False
            else:
                print("✗ 无效选择")
                input("\n按Enter继续...")
    
    def admin_menu(self):
        """管理员菜单"""
        print("\n管理员功能开发中...")
        input("\n按Enter退出...")
        self.running = False
    
    # ==================== 学生功能实现 ====================
    
    def view_my_courses(self):
        """查看我的课程"""
        self.clear_screen()
        print("\n【我的课程】")
        print("-" * 80)
        
        courses = db.get_enrolled_courses(self.current_user['user_id'])
        if not courses:
            print("您还没有选修任何课程")
        else:
            print(f"{'课程代码':<15} {'课程名称':<20} {'学分':<8} {'学期':<15} {'教师':<10}")
            print("-" * 80)
            for course in courses:
                print(f"{course['course_code']:<15} {course['course_name']:<20} "
                      f"{course['credit']:<8} {course['semester']:<15} {course['teacher_name']:<10}")
        
        input("\n按Enter返回...")
    
    def view_assignments(self):
        """查看作业列表"""
        self.clear_screen()
        print("\n【作业列表】")
        
        # 选择课程
        courses = db.get_enrolled_courses(self.current_user['user_id'])
        if not courses:
            print("您还没有选修任何课程")
            input("\n按Enter返回...")
            return
        
        print("\n您的课程:")
        for i, course in enumerate(courses, 1):
            print(f"{i}. {course['course_code']} - {course['course_name']}")
        
        choice = input("\n选择课程编号 (0返回): ").strip()
        if choice == '0':
            return
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(courses):
                course_code = courses[idx]['course_code']
                assignments = db.get_assignments_by_course(course_code)
                
                print(f"\n课程: {courses[idx]['course_name']}")
                print("-" * 80)
                if not assignments:
                    print("该课程暂无作业")
                else:
                    for i, assign in enumerate(assignments, 1):
                        print(f"\n{i}. {assign['title']}")
                        print(f"   描述: {assign['description']}")
                        print(f"   截止时间: {assign['due_date']}")
                        print(f"   满分: {assign['max_score']}")
        except (ValueError, IndexError):
            print("✗ 无效选择")
        
        input("\n按Enter返回...")
    
    def submit_assignment(self):
        """提交作业"""
        self.clear_screen()
        print("\n【提交作业】")
        
        # 选择课程
        courses = db.get_enrolled_courses(self.current_user['user_id'])
        if not courses:
            print("您还没有选修任何课程")
            input("\n按Enter返回...")
            return
        
        print("\n您的课程:")
        for i, course in enumerate(courses, 1):
            print(f"{i}. {course['course_code']} - {course['course_name']}")
        
        course_choice = input("\n选择课程编号 (0返回): ").strip()
        if course_choice == '0':
            return
        
        try:
            course_idx = int(course_choice) - 1
            if 0 <= course_idx < len(courses):
                course_code = courses[course_idx]['course_code']
                assignments = db.get_assignments_by_course(course_code)
                
                if not assignments:
                    print("该课程暂无作业")
                    input("\n按Enter返回...")
                    return
                
                print(f"\n课程 {courses[course_idx]['course_name']} 的作业:")
                for i, assign in enumerate(assignments, 1):
                    print(f"{i}. {assign['title']} (截止: {assign['due_date']})")
                
                assign_choice = input("\n选择作业编号 (0返回): ").strip()
                if assign_choice == '0':
                    return
                
                assign_idx = int(assign_choice) - 1
                if 0 <= assign_idx < len(assignments):
                    assign_id = assignments[assign_idx]['assign_id']
                    
                    print(f"\n提交作业: {assignments[assign_idx]['title']}")
                    print("请输入作业内容 (输入END结束):")
                    content_lines = []
                    while True:
                        line = input()
                        if line.upper() == 'END':
                            break
                        content_lines.append(line)
                    
                    content = '\n'.join(content_lines)
                    if content.strip():
                        # 获取下一个submission_id
                        from config import TABLES
                        submission_id = db.get_next_id(TABLES['submission'], 'submission_id')
                        
                        if db.submit_assignment(submission_id, assign_id,
                                              self.current_user['user_id'], content):
                            print("✓ 作业提交成功！")
                        else:
                            print("✗ 作业提交失败")
                    else:
                        print("✗ 作业内容不能为空")
        except (ValueError, IndexError):
            print("✗ 无效选择")
        
        input("\n按Enter返回...")
    
    def view_my_submissions(self):
        """查看我的提交记录"""
        self.clear_screen()
        print("\n【我的提交记录】")
        print("-" * 100)
        
        submissions = db.get_student_submissions(self.current_user['user_id'])
        if not submissions:
            print("您还没有提交任何作业")
        else:
            print(f"{'作业标题':<30} {'提交时间':<20} {'状态':<12} {'成绩':<10}")
            print("-" * 100)
            for sub in submissions:
                score_str = f"{sub['score']:.1f}" if sub['score'] is not None else "未批改"
                status_map = {
                    'submitted': '已提交',
                    'graded': '已批改',
                    'late': '逾期提交'
                }
                status = status_map.get(sub['status'], sub['status'])
                print(f"{sub['assignment_title']:<30} {str(sub['submit_time']):<20} "
                      f"{status:<12} {score_str:<10}")
        
        input("\n按Enter返回...")
    
    def view_my_grades(self):
        """查看成绩"""
        self.clear_screen()
        print("\n【我的成绩】")
        print("-" * 100)
        
        submissions = db.get_student_submissions(self.current_user['user_id'])
        graded = [s for s in submissions if s['score'] is not None]
        
        if not graded:
            print("暂无成绩记录")
        else:
            print(f"{'作业标题':<30} {'成绩':<10} {'反馈':<40}")
            print("-" * 100)
            for sub in graded:
                feedback = sub['feedback'] if sub['feedback'] else "无"
                print(f"{sub['assignment_title']:<30} {sub['score']:<10.1f} {feedback:<40}")
        
        input("\n按Enter返回...")
    
    # ==================== 教师功能实现 ====================
    
    def view_teacher_courses(self):
        """查看教师课程"""
        self.clear_screen()
        print("\n【我的课程】")
        print("-" * 80)
        
        courses = db.get_courses_by_teacher(self.current_user['user_id'])
        if not courses:
            print("您还没有任教课程")
        else:
            print(f"{'课程代码':<15} {'课程名称':<25} {'学分':<8} {'学期':<15}")
            print("-" * 80)
            for course in courses:
                print(f"{course['course_code']:<15} {course['course_name']:<25} "
                      f"{course['credit']:<8} {course['semester']:<15}")
        
        input("\n按Enter返回...")
    
    def create_assignment(self):
        """发布作业"""
        self.clear_screen()
        print("\n【发布作业】")
        
        courses = db.get_courses_by_teacher(self.current_user['user_id'])
        if not courses:
            print("您还没有任教课程")
            input("\n按Enter返回...")
            return
        
        print("\n您的课程:")
        for i, course in enumerate(courses, 1):
            print(f"{i}. {course['course_code']} - {course['course_name']}")
        
        choice = input("\n选择课程编号 (0返回): ").strip()
        if choice == '0':
            return
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(courses):
                course_code = courses[idx]['course_code']
                
                print(f"\n为课程 {courses[idx]['course_name']} 发布作业:")
                title = input("作业标题: ").strip()
                description = input("作业描述: ").strip()
                due_date = input("截止日期 (YYYY-MM-DD HH:MM:SS): ").strip()
                max_score = input("满分 (默认100): ").strip() or "100"
                
                if title and description and due_date:
                    from config import TABLES
                    assign_id = db.get_next_id(TABLES['assignment'], 'assign_id')
                    
                    if db.create_assignment(assign_id, course_code, title,
                                          description, due_date, float(max_score)):
                        print("✓ 作业发布成功！")
                    else:
                        print("✗ 作业发布失败")
                else:
                    print("✗ 请填写完整信息")
        except (ValueError, IndexError):
            print("✗ 无效输入")
        
        input("\n按Enter返回...")
    
    def view_course_submissions(self):
        """查看作业提交"""
        self.clear_screen()
        print("\n【作业提交情况】")
        
        courses = db.get_courses_by_teacher(self.current_user['user_id'])
        if not courses:
            print("您还没有任教课程")
            input("\n按Enter返回...")
            return
        
        print("\n您的课程:")
        for i, course in enumerate(courses, 1):
            print(f"{i}. {course['course_code']} - {course['course_name']}")
        
        choice = input("\n选择课程编号 (0返回): ").strip()
        if choice == '0':
            return
        
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(courses):
                course_code = courses[idx]['course_code']
                submissions = db.get_course_submissions(course_code)
                
                print(f"\n课程: {courses[idx]['course_name']}")
                print("-" * 100)
                if not submissions:
                    print("暂无提交记录")
                else:
                    print(f"{'作业标题':<25} {'学生':<12} {'提交时间':<20} {'状态':<12} {'成绩':<10}")
                    print("-" * 100)
                    for sub in submissions:
                        score_str = f"{sub['score']:.1f}" if sub['score'] else "未批改"
                        status_map = {'submitted': '已提交', 'graded': '已批改', 'late': '逾期'}
                        status = status_map.get(sub['status'], sub['status'])
                        print(f"{sub['assignment_title']:<25} {sub['student_name']:<12} "
                              f"{str(sub['submit_time']):<20} {status:<12} {score_str:<10}")
        except (ValueError, IndexError):
            print("✗ 无效选择")
        
        input("\n按Enter返回...")
    
    def grade_assignment(self):
        """批改作业"""
        self.clear_screen()
        print("\n【批改作业】")
        
        courses = db.get_courses_by_teacher(self.current_user['user_id'])
        if not courses:
            print("您还没有任教课程")
            input("\n按Enter返回...")
            return
        
        print("\n您的课程:")
        for i, course in enumerate(courses, 1):
            print(f"{i}. {course['course_code']} - {course['course_name']}")
        
        course_choice = input("\n选择课程编号 (0返回): ").strip()
        if course_choice == '0':
            return
        
        try:
            course_idx = int(course_choice) - 1
            if 0 <= course_idx < len(courses):
                course_code = courses[course_idx]['course_code']
                submissions = db.get_course_submissions(course_code)
                
                # 只显示未批改的
                ungraded = [s for s in submissions if s['status'] == 'submitted']
                
                if not ungraded:
                    print("暂无待批改作业")
                    input("\n按Enter返回...")
                    return
                
                print(f"\n课程 {courses[course_idx]['course_name']} - 待批改作业:")
                print("-" * 80)
                for i, sub in enumerate(ungraded, 1):
                    print(f"{i}. {sub['assignment_title']} - {sub['student_name']} "
                          f"(提交于 {sub['submit_time']})")
                
                sub_choice = input("\n选择要批改的作业编号 (0返回): ").strip()
                if sub_choice == '0':
                    return
                
                sub_idx = int(sub_choice) - 1
                if 0 <= sub_idx < len(ungraded):
                    submission_id = ungraded[sub_idx]['submission_id']
                    
                    print(f"\n批改: {ungraded[sub_idx]['assignment_title']}")
                    print(f"学生: {ungraded[sub_idx]['student_name']}")
                    score = input("成绩 (0-100): ").strip()
                    feedback = input("评语: ").strip()
                    
                    if score:
                        from config import TABLES
                        grade_id = db.get_next_id(TABLES['grade'], 'grade_id')
                        
                        if db.grade_submission(grade_id, submission_id, float(score),
                                             self.current_user['user_id'], feedback):
                            print("✓ 批改成功！")
                        else:
                            print("✗ 批改失败")
                    else:
                        print("✗ 请输入成绩")
        except (ValueError, IndexError):
            print("✗ 无效输入")
        
        input("\n按Enter返回...")
    
    def view_teacher_stats(self):
        """查看教师统计"""
        print("\n统计功能开发中...")
        input("\n按Enter返回...")
    
    def confirm_exit(self) -> bool:
        """确认退出"""
        choice = input("\n确定要退出系统吗? (y/n): ").strip().lower()
        return choice == 'y'


def main():
    """主函数"""
    try:
        system = OnlineHomeworkSystem()
        system.start()
        print("\n谢谢使用，再见！")
    except KeyboardInterrupt:
        print("\n\n程序被用户中断")
    except Exception as e:
        print(f"\n程序发生错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
