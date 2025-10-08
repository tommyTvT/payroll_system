from flask_sqlalchemy import SQLAlchemy
from config import Config

# 使用统一的db实例
db = SQLAlchemy()

def init_database(app):
    """初始化数据库"""
    # 导入模型以注册表
    from models.user import User
    from models.position import Position
    from models.work_record import WorkRecord
    
    db.init_app(app)
    
    with app.app_context():
        # 创建所有表
        db.create_all()
        
        # 创建默认数据
        create_default_data()

def create_default_data():
    """创建默认数据"""
    from models.position import Position
    from models.user import User
    
    # 创建默认岗位
    Position.create_default_positions(Config.DEFAULT_POSITIONS)
    
    # 创建默认管理员账户
    admin = User.create_admin_user(
        Config.DEFAULT_ADMIN_USERNAME, 
        Config.DEFAULT_ADMIN_PASSWORD
    )
    
    if admin:
        db.session.add(admin)
    
    db.session.commit()