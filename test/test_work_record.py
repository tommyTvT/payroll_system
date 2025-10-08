import requests
import json
import datetime

def test_work_record_submission():
    print("=== 测试员工提交工作记录功能 ===\n")
    
    # 1. 员工登录
    print("1. 员工登录...")
    login_url = 'http://127.0.0.1:5000/api/login'
    login_data = {
        'username': 'test_employee',
        'password': 'test123'
    }
    
    try:
        login_response = requests.post(login_url, json=login_data)
        print(f"登录响应状态码: {login_response.status_code}")
        
        if login_response.status_code == 200:
            login_result = login_response.json()
            if login_result['success']:
                token = login_result['token']
                print("✅ 员工登录成功，获取到token")
                
                headers = {
                    'Content-Type': 'application/json',
                    'Authorization': f'Bearer {token}'
                }
                
                # 2. 提交工作记录
                print("\n2. 提交工作记录...")
                work_record_url = 'http://127.0.0.1:5000/api/work-records'
                today = datetime.datetime.now().strftime('%Y-%m-%d')
                work_data = {
                    'work_date': today,
                    'work_hours': 8.5,
                    'description': '测试工作内容'
                }
                
                submit_response = requests.post(work_record_url, json=work_data, headers=headers)
                print(f"提交工作记录响应状态码: {submit_response.status_code}")
                print(f"提交工作记录响应内容: {submit_response.text}")
                
                if submit_response.status_code == 200:
                    submit_result = submit_response.json()
                    if submit_result['success']:
                        print("✅ 工作记录提交成功")
                        
                        # 3. 获取工作记录验证
                        print("\n3. 获取工作记录验证...")
                        get_response = requests.get(work_record_url, headers=headers)
                        if get_response.status_code == 200:
                            get_result = get_response.json()
                            if get_result['success']:
                                records = get_result['records']
                                print(f"✅ 获取到 {len(records)} 条工作记录")
                                for record in records:
                                    print(f"   日期: {record['work_date']}, 小时: {record['work_hours']}, 内容: {record['description']}")
                            else:
                                print("❌ 获取工作记录失败")
                        else:
                            print("❌ 获取工作记录请求失败")
                    else:
                        print(f"❌ 提交失败: {submit_result['message']}")
                else:
                    print("❌ 提交工作记录请求失败")
            else:
                print(f"❌ 登录失败: {login_result['message']}")
        else:
            print("❌ 登录请求失败")
            
    except Exception as e:
        print(f"❌ 请求错误: {e}")

def test_admin_login_on_employee_page():
    print("\n=== 测试管理员在员工页面登录 ===\n")
    
    # 管理员在员工页面登录
    print("1. 管理员在员工页面登录...")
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
                print("✅ 管理员登录成功（API层面）")
                print("前端应该显示'登录失败，请检查用户名和密码'")
            else:
                print(f"❌ 登录失败: {login_result['message']}")
        else:
            print("❌ 登录请求失败")
            
    except Exception as e:
        print(f"❌ 请求错误: {e}")

if __name__ == "__main__":
    test_work_record_submission()
    test_admin_login_on_employee_page()