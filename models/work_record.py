from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

# 使用统一的db实例
from utils.database import db

class WorkRecord(db.Model):
    """工作记录模型"""
    __tablename__ = 'work_record'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    work_date = db.Column(db.Date, nullable=False)
    model_type = db.Column(db.String(100), nullable=False)  # 型号
    quantity = db.Column(db.Integer, nullable=False)  # 数量
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """转换为字典格式"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else None,
            'work_date': self.work_date.isoformat(),
            'model_type': self.model_type,
            'quantity': self.quantity,
            'created_at': self.created_at.isoformat()
        }
    
    @classmethod
    def get_user_records(cls, user_id, page=1, per_page=10):
        """获取用户的工作记录（分页）"""
        query = cls.query.filter_by(user_id=user_id)
        return query.order_by(cls.work_date.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
    
    @classmethod
    def get_all_records(cls, page=1, per_page=10, start_date=None, end_date=None, user_id=None):
        """获取所有工作记录（分页和筛选）"""
        query = cls.query
        
        # 按员工筛选
        if user_id:
            query = query.filter_by(user_id=user_id)
        
        # 按时间范围筛选
        if start_date:
            try:
                start_date_obj = datetime.strptime(start_date, '%Y-%m-%d').date()
                query = query.filter(cls.work_date >= start_date_obj)
            except ValueError:
                pass  # 忽略日期格式错误
        
        if end_date:
            try:
                end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
                query = query.filter(cls.work_date <= end_date_obj)
            except ValueError:
                pass  # 忽略日期格式错误
        
        return query.order_by(cls.work_date.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )
    
    def __repr__(self):
        return f'<WorkRecord {self.user_id} {self.work_date}>'