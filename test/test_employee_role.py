import requests
import json

def test_employee_role():
    print("=== 测试新创建用户角色为员工 ===\n")
    
    # 1. 登录获取token
    print("1. 登录获取token...")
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
                
                headers = {
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {token}'
                }
                
                # 2. 创建测试员工用户
                print("\n2. 创建测试员工用户...")
                create_user_url = 'http://127.0.0.1:5000/api/admin/users'
                user_data = {
                    'username': 'test_employee',
                    'password': 'test123',
                    'role': 'employee'  # 即使前端传了role，后端也会固定为employee
                }
                
                create_response = requests.post(create_user_url, json=user_data, headers=headers)
                print(f"创建用户响应状态码: {create_response.status_code}")
                print(f"创建用户响应内容: {create_response.text}")
                
                if create_response.status_code == 200:
                    print("✅ 测试员工用户创建成功")
                    
                    # 3. 获取用户列表验证角色
                    print("\n3. 获取用户列表验证角色...")
                    users_response = requests.get(create_user_url, headers=headers)
                    if users_response.status_code == 200:
                        users_result = users_response.json()
                        test_user = None
                        for user in users_result['users']:
                            if user['username'] == 'test_employee':
                                test_user = user
                                break
                        
                        if test_user:
                            print(f"✅ 找到测试用户: {test_user['username']}")
                            print(f"   用户ID: {test_user['id']}")
                            print(f"   创建时间: {test_user['created_at']}")
                            
                            # 4. 测试新用户登录
                            print("\n4. 测试新用户登录...")
                            employee_login_data = {
                                'username': 'test_employee',
                                'password': 'test123'
                            }
                            
                            employee_login_response = requests.post(login_url, json=employee_login_data)
                            if employee_login_response.status_code == 200:
                                employee_login_result = employee_login_response.json()
                                if employee_login_result['success']:
                                    employee_user = employee_login_result['user']
                                    print(f"✅ 员工登录成功")
                                    print(f"   用户名: {employee_user['username']}")
                                    print(f"   角色: {employee_user['role']}")
                                    print(f"   用户ID: {employee_user['id']}")
                                    
                                    if employee_user['role'] == 'employee':
                                        print("✅ 验证成功：新创建用户角色为员工")
                                    else:
                                        print("❌ 验证失败：新创建用户角色不是员工")
                                else:
                                    print(f"❌ 员工登录失败: {employee_login_result['message']}")
                            else:
                                print("❌ 员工登录请求失败")
                        else:
                            print("❌ 未找到测试用户")
                    else:
                        print("❌ 获取用户列表失败")
                else:
                    print("❌ 创建测试员工用户失败")
            else:
                print(f"❌ 登录失败: {login_result['message']}")
        else:
            print("❌ 登录请求失败")
            
    except Exception as e:
        print(f"❌ 请求错误: {e}")

if __name__ == "__main__":
    test_employee_role()