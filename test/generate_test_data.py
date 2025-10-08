from app.factory import create_app
from utils.database import db
from models.user import User
from models.position import Position
from models.work_record import WorkRecord
from datetime import datetime, timedelta
import random

def generate_test_data():
    app = create_app()
    
    with app.app_context():
        # 清空现有数据
        db.drop_all()
        db.create_all()
        
        print("开始生成测试数据...")
        
        # 创建岗位
        positions = []
        position_names = ["操作工", "质检员", "包装工", "技术员", "管理员"]
        for name in position_names:
            position = Position(name=name)
            db.session.add(position)
            positions.append(position)
        
        db.session.commit()
        print(f"创建了 {len(positions)} 个岗位")
        
        # 创建10个员工
        users = []
        for i in range(1, 11):
            username = f"员工{i:02d}"
            password = "123456"
            position = random.choice(positions)
            
            user = User()
            user.username = username
            user.role = 'user'
            user.position_id = position.id
            user.set_password(password)
            db.session.add(user)
            users.append(user)
        
        # 创建管理员
        admin = User()
        admin.username = "admin"
        admin.role = 'admin'
        admin.set_password("admin123")
        db.session.add(admin)
        users.append(admin)
        
        db.session.commit()
        print(f"创建了 {len(users)} 个用户（包含1个管理员）")
        
        # 生成工作记录（最近3个月）
        model_types = ["A001", "B002", "C003", "D004", "E005", "F006", "G007", "H008"]
        
        for user in users:
            if user.role == 'admin':
                continue  # 跳过管理员
                
            print(f"为员工 {user.username} 生成工作记录...")
            
            # 生成最近3个月的数据
            for month_offset in range(3, 0, -1):
                # 计算月份的开始和结束日期
                today = datetime.now().date()
                target_month = today.month - month_offset
                target_year = today.year
                
                if target_month <= 0:
                    target_month += 12
                    target_year -= 1
                
                # 该月的第一天
                start_date = datetime(target_year, target_month, 1).date()
                
                # 该月的最后一天
                if target_month == 12:
                    end_date = datetime(target_year + 1, 1, 1).date() - timedelta(days=1)
                else:
                    end_date = datetime(target_year, target_month + 1, 1).date() - timedelta(days=1)
                
                # 生成10个工作记录（随机分布在月份中）
                for day in range(1, 11):
                    # 随机选择一天（确保在月份范围内）
                    work_date = start_date + timedelta(days=random.randint(0, (end_date - start_date).days))
                    
                    # 确保同一天不会重复提交记录
                    existing = WorkRecord.query.filter_by(
                        user_id=user.id, 
                        work_date=work_date
                    ).first()
                    
                    if existing:
                        continue  # 如果当天已有记录，跳过
                    
                    model_type = random.choice(model_types)
                    quantity = random.randint(1, 100)
                    
                    work_record = WorkRecord(
                        user_id=user.id,
                        work_date=work_date,
                        model_type=model_type,
                        quantity=quantity
                    )
                    db.session.add(work_record)
        
        db.session.commit()
        print("工作记录生成完成！")
        
        # 统计生成的数据
        total_records = WorkRecord.query.count()
        print(f"总共生成了 {total_records} 条工作记录")
        
        # 显示每个员工的工作记录数量
        print("\n各员工工作记录统计：")
        for user in users:
            if user.role == 'user':
                record_count = WorkRecord.query.filter_by(user_id=user.id).count()
                position_name = user.position.name if user.position else "未分配"
                print(f"{user.username} ({position_name}): {record_count} 条记录")
        
        print("\n测试数据生成完成！")
        print("管理员账号：admin / admin123")
        print("员工账号：员工01 - 员工10 / 123456")

if __name__ == "__main__":
    generate_test_data()