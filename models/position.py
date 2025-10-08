from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# 使用统一的db实例
from utils.database import db

class Position(db.Model):
    """岗位模型"""
    __tablename__ = 'position'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'name': self.name,
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def create_default_positions(cls, position_names):
        """创建默认岗位"""
        for pos_name in position_names:
            position = cls.query.filter_by(name=pos_name).first()
            if not position:
                position = cls(name=pos_name)
                db.session.add(position)
    
    def __repr__(self):
        return f'<Position {self.name}>'