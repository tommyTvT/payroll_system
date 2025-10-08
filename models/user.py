from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# 使用统一的db实例
from utils.database import db

class User(db.Model):
    """用户模型"""
    __tablename__ = 'user'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin' 或 'employee'
    position_id = db.Column(db.Integer, db.ForeignKey('position.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    position = db.relationship('Position', backref=db.backref('users', lazy=True))
    work_records = db.relationship('WorkRecord', backref='user', lazy=True)
    
    def set_password(self, password):
        """设置密码哈希"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """验证密码"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'username': self.username,
            'role': self.role,
            'position': self.position.name if self.position else None,
            'position_id': self.position_id,
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def create_admin_user(cls, username, password):
        """创建管理员用户"""
        admin = cls.query.filter_by(username=username).first()
        if not admin:
            admin = cls(username=username, role='admin')
            admin.set_password(password)
            db.session.add(admin)
            return admin
        return None
    
    def __repr__(self):
        return f'<User {self.username}>'