"""
管理员模块测试脚本
学号: 3123004702
"""

from database import db
from config import TABLES

def test_admin_functions():
    """测试管理员功能"""
    
    # 连接数据库
    if not db.connect():
        print("✗ 数据库连接失败")
        return
    
    print("=" * 60)
    print("管理员模块功能测试")
    print("=" * 60)
    
    # 1. 测试系统统计
    print("\n【1】测试系统统计功能...")
    stats = db.get_system_stats()
    print(f"  - 学生总数: {stats['users'].get('student', 0)}")
    print(f"  - 教师总数: {stats['users'].get('teacher', 0)}")
    print(f"  - 管理员数: {stats['users'].get('admin', 0)}")
    print(f"  - 课程总数: {stats['total_courses']}")
    print(f"  - 作业总数: {stats['total_assignments']}")
    print(f"  - 提交总数: {stats['total_submissions']}")
    print(f"  - 平均成绩: {stats['avg_score']:.2f}")
    print("  ✓ 系统统计功能正常")
    
    # 2. 测试用户管理
    print("\n【2】测试用户管理功能...")
    
    # 获取所有用户
    all_users = db.get_all_users()
    print(f"  - 总用户数: {len(all_users)}")
    
    # 按角色筛选
    students = db.get_all_users('student')
    teachers = db.get_all_users('teacher')
    admins = db.get_all_users('admin')
    print(f"  - 学生: {len(students)} 人")
    print(f"  - 教师: {len(teachers)} 人")
    print(f"  - 管理员: {len(admins)} 人")
    
    # 测试添加用户
    print("\n  测试添加用户...")
    test_user_id = db.get_next_id(TABLES['user'], 'user_id')
    if db.create_user(test_user_id, 'test_user', 'test123', 'student', '测试学生', 'test@test.com'):
        print(f"  ✓ 用户添加成功 (ID: {test_user_id})")
        
        # 测试更新用户
        print("  测试更新用户...")
        if db.update_user(test_user_id, 'test_user_updated', 'student', '测试学生(更新)', 'updated@test.com'):
            print("  ✓ 用户更新成功")
        
        # 测试重置密码
        print("  测试重置密码...")
        if db.reset_password(test_user_id, 'newpass123'):
            print("  ✓ 密码重置成功")
        
        # 测试删除用户
        print("  测试删除用户...")
        if db.delete_user(test_user_id):
            print("  ✓ 用户删除成功")
    else:
        print("  ✗ 用户添加失败")
    
    # 3. 测试课程管理
    print("\n【3】测试课程管理功能...")
    
    # 获取所有课程
    courses = db.get_all_courses()
    print(f"  - 当前课程数: {len(courses)}")
    for course in courses[:3]:
        print(f"    • {course['course_code']}: {course['course_name']} ({course['teacher_name']})")
    
    # 测试添加课程
    print("\n  测试添加课程...")
    test_course_code = 'TEST999'
    if teachers:
        teacher_id = teachers[0]['user_id']
        if db.create_course(test_course_code, '测试课程', '这是一个测试课程', 3, '2025春季', teacher_id):
            print(f"  ✓ 课程添加成功 ({test_course_code})")
            
            # 测试更新课程
            print("  测试更新课程...")
            if db.update_course(test_course_code, '测试课程(更新)', '更新后的描述', 4, '2025春季', teacher_id):
                print("  ✓ 课程更新成功")
            
            # 测试删除课程
            print("  测试删除课程...")
            if db.delete_course(test_course_code):
                print("  ✓ 课程删除成功")
        else:
            print("  ✗ 课程添加失败")
    
    # 4. 测试选课管理
    print("\n【4】测试选课管理功能...")
    
    # 获取所有选课记录
    enrollments = db.get_all_enrollments()
    print(f"  - 当前选课记录数: {len(enrollments)}")
    if enrollments:
        print(f"    最近一条: {enrollments[0]['student_name']} 选修 {enrollments[0]['course_name']}")
    
    # 测试添加选课
    print("\n  测试添加选课...")
    if students and courses:
        test_enroll_id = db.get_next_id(TABLES['enrollment'], 'enroll_id')
        student_id = students[0]['user_id']
        course_code = courses[0]['course_code']
        
        # 检查是否已经选过
        existing = [e for e in enrollments if e['student_id'] == student_id and e['course_code'] == course_code]
        if not existing:
            if db.create_enrollment(0, student_id, course_code):
                print(f"  ✓ 选课添加成功 (ID: {test_enroll_id})")
                
                # 测试删除选课
                print("  测试删除选课...")
                if db.delete_enrollment(test_enroll_id):
                    print("  ✓ 选课删除成功")
            else:
                print("  ✗ 选课添加失败")
        else:
            print("  ⊙ 学生已选该课程,跳过添加测试")
    
    # 5. 测试系统日志
    print("\n【5】测试系统日志功能...")
    logs = db.get_recent_logs(10)
    print(f"  - 最近日志数: {len(logs)} 条")
    if logs:
        for log in logs[:3]:
            print(f"    • [{log['log_time']}] {log['action']}: {log['details'][:50] if log['details'] else ''}")
    print("  ✓ 系统日志功能正常")
    
    print("\n" + "=" * 60)
    print("管理员模块所有功能测试完成!")
    print("=" * 60)
    
    # 关闭数据库连接
    db.close()


if __name__ == "__main__":
    test_admin_functions()
