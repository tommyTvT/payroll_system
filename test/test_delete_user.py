import requests
import json
import time

def test_delete_user():
    print("=== 测试删除用户功能 ===\n")
    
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
                
                # 2. 创建测试用户
                print("\n2. 创建测试用户...")
                create_user_url = 'http://127.0.0.1:5000/api/admin/users'
                user_data = {
                    'username': 'test_delete_user',
                    'password': 'test123',
                    'role': 'employee'
                }
                
                create_response = requests.post(create_user_url, json=user_data, headers=headers)
                print(f"创建用户响应状态码: {create_response.status_code}")
                print(f"创建用户响应内容: {create_response.text}")
                
                if create_response.status_code == 200:
                    print("✅ 测试用户创建成功")
                    
                    # 3. 获取用户列表找到测试用户的ID
                    print("\n3. 获取用户列表...")
                    users_response = requests.get(create_user_url, headers=headers)
                    if users_response.status_code == 200:
                        users_result = users_response.json()
                        test_user = None
                        for user in users_result['users']:
                            if user['username'] == 'test_delete_user':
                                test_user = user
                                break
                        
                        if test_user:
                            print(f"✅ 找到测试用户，ID: {test_user['id']}")
                            
                            # 4. 删除测试用户
                            print("\n4. 删除测试用户...")
                            delete_url = f'http://127.0.0.1:5000/api/admin/users/{test_user["id"]}'
                            delete_response = requests.delete(delete_url, headers=headers)
                            print(f"删除用户响应状态码: {delete_response.status_code}")
                            print(f"删除用户响应内容: {delete_response.text}")
                            
                            if delete_response.status_code == 200:
                                print("✅ 删除用户成功")
                                
                                # 5. 验证用户已被删除
                                print("\n5. 验证用户已被删除...")
                                users_response2 = requests.get(create_user_url, headers=headers)
                                if users_response2.status_code == 200:
                                    users_result2 = users_response2.json()
                                    user_exists = False
                                    for user in users_result2['users']:
                                        if user['username'] == 'test_delete_user':
                                            user_exists = True
                                            break
                                    
                                    if not user_exists:
                                        print("✅ 验证成功：测试用户已被删除")
                                    else:
                                        print("❌ 验证失败：测试用户仍然存在")
                                else:
                                    print("❌ 获取用户列表失败")
                            else:
                                print("❌ 删除用户失败")
                        else:
                            print("❌ 未找到测试用户")
                    else:
                        print("❌ 获取用户列表失败")
                else:
                    print("❌ 创建测试用户失败")
            else:
                print(f"❌ 登录失败: {login_result['message']}")
        else:
            print("❌ 登录请求失败")
            
    except Exception as e:
        print(f"❌ 请求错误: {e}")

if __name__ == "__main__":
    test_delete_user()