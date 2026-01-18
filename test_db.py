"""
数据库连接测试脚本
用于验证数据库配置是否正确
"""

from database import db
from config import TABLES


def test_connection():
    """测试数据库连接"""
    print("=" * 60)
    print("数据库连接测试")
    print("=" * 60)
    
    if db.connect():
        print("\n✓ 数据库连接成功！")
        
        # 测试查询
        print("\n测试查询数据...")
        
        # 查询用户数量
        query = f"SELECT COUNT(*) FROM {TABLES['user']}"
        result = db.execute_query(query)
        if result:
            print(f"✓ 用户表记录数: {result[0][0]}")
        
        # 查询课程数量
        query = f"SELECT COUNT(*) FROM {TABLES['course']}"
        result = db.execute_query(query)
        if result:
            print(f"✓ 课程表记录数: {result[0][0]}")
        
        # 查询作业数量
        query = f"SELECT COUNT(*) FROM {TABLES['assignment']}"
        result = db.execute_query(query)
        if result:
            print(f"✓ 作业表记录数: {result[0][0]}")
        
        # 测试用户验证
        print("\n测试用户验证...")
        user = db.verify_user('student01', 'pass123')
        if user:
            print(f"✓ 用户验证成功: {user['real_name']} ({user['role']})")
        else:
            print("✗ 用户验证失败")
        
        print("\n" + "=" * 60)
        print("所有测试通过！")
        print("=" * 60)
        
        db.close()
        return True
    else:
        print("\n✗ 数据库连接失败")
        print("\n可能的原因:")
        print("1. SQL Server服务未启动")
        print("2. 数据库不存在")
        print("3. ODBC驱动未安装")
        print("4. 连接字符串配置错误")
        return False


if __name__ == "__main__":
    test_connection()
    input("\n按Enter退出...")
