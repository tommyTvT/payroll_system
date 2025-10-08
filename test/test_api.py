import requests
import json
import time

def test_api():
    print("=== 工资管理系统API测试 ===\n")
    
    # 1. 测试登录
    print("1. 测试登录...")
    login_url = 'http://127.0.0.1:5000/api/login'
    login_data = {
        'username': 'admin',
        'password': 'admin123'
    }
    
    try:
        login_response = requests.post(login_url, json=login_data)
        print(f"登录响应状态码: {login_response.status_code}")
        
        if login_response.status_code == 200:
            login_result = login_response.json()
            if login_result['success']:
                token = login_result['token']
                print("✅ 登录成功，获取到token")
                
                # 2. 测试创建用户
                print("\n2. 测试创建用户...")
                create_user_url = 'http://127.0.0.1:5000/api/admin/users'
                headers = {
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {token}'
                }
                user_data = {
                    'username': 'testuser',
                    'password': 'test123',
                    'role': 'employee'
                }
                
                create_response = requests.post(create_user_url, json=user_data, headers=headers)
                print(f"创建用户响应状态码: {create_response.status_code}")
                print(f"创建用户响应内容: {create_response.text}")
                
                if create_response.status_code == 200:
                    print("✅ 创建用户成功")
                else:
                    print("❌ 创建用户失败")
                
                # 3. 测试获取用户列表
                print("\n3. 测试获取用户列表...")
                users_response = requests.get(create_user_url, headers=headers)
                print(f"获取用户列表响应状态码: {users_response.status_code}")
                print(f"获取用户列表响应内容: {users_response.text}")
                
                if users_response.status_code == 200:
                    print("✅ 获取用户列表成功")
                else:
                    print("❌ 获取用户列表失败")
                    
            else:
                print(f"❌ 登录失败: {login_result['message']}")
        else:
            print("❌ 登录请求失败")
            
    except Exception as e:
        print(f"❌ 请求错误: {e}")

if __name__ == "__main__":
    test_api()