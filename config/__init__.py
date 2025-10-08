# 配置文件
import os
from datetime import timedelta

class Config:
    """基础配置类"""
    SQLALCHEMY_DATABASE_URI = 'sqlite:///salary_management.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = 'your-secret-key-change-in-production'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # 默认岗位
    DEFAULT_POSITIONS = ['木工', '包装', '质检', '搬运']
    
    # 默认管理员账户
    DEFAULT_ADMIN_USERNAME = 'admin'
    DEFAULT_ADMIN_PASSWORD = 'admin123'

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    # 生产环境应该使用环境变量
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', Config.JWT_SECRET_KEY)

config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}