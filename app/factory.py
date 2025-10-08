from flask import Flask
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from flask_sqlalchemy import SQLAlchemy
from config import config
from utils.database import init_database

def create_app(config_name='default'):
    """应用工厂函数"""
    app = Flask(__name__)
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 初始化扩展
    CORS(app)
    JWTManager(app)
    
    # 初始化数据库
    init_database(app)
    
    # 注册蓝图
    register_blueprints(app)
    
    return app

def register_blueprints(app):
    """注册所有蓝图"""
    from routes.auth import auth_bp
    from routes.positions import positions_bp
    from routes.users import users_bp
    from routes.work_records import work_records_bp
    from routes.static import static_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(positions_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(work_records_bp)
    app.register_blueprint(static_bp)