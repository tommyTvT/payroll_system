from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.user import User
from models.position import Position
from utils.response import success_response, error_response
from utils.database import db

positions_bp = Blueprint('positions', __name__)

@positions_bp.route('/api/positions', methods=['GET'])
@jwt_required()
def get_positions():
    """获取岗位列表"""
    positions = Position.query.all()
    position_list = [p.to_dict() for p in positions]
    return success_response({'positions': position_list})

@positions_bp.route('/api/admin/positions', methods=['POST'])
@jwt_required()
def create_position():
    """创建岗位（管理员）"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if current_user.role != 'admin':
        return error_response('权限不足', 403)
    
    data = request.get_json()
    if not data:
        return error_response('请求数据为空', 400)
    
    name = data.get('name')
    if not name:
        return error_response('岗位名称不能为空', 400)
    
    if Position.query.filter_by(name=name).first():
        return error_response('岗位名称已存在', 400)
    
    position = Position(name=name)
    db.session.add(position)
    db.session.commit()
    
    return success_response(message='岗位创建成功')

@positions_bp.route('/api/admin/positions/<int:position_id>', methods=['PUT'])
@jwt_required()
def update_position(position_id):
    """修改岗位（管理员）"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if current_user.role != 'admin':
        return error_response('权限不足', 403)
    
    position = Position.query.get(position_id)
    if not position:
        return error_response('岗位不存在', 404)
    
    data = request.get_json()
    if not data:
        return error_response('请求数据为空', 400)
    
    name = data.get('name')
    if not name:
        return error_response('岗位名称不能为空', 400)
    
    existing_position = Position.query.filter(
        Position.name == name, 
        Position.id != position_id
    ).first()
    
    if existing_position:
        return error_response('岗位名称已存在', 400)
    
    position.name = name
    db.session.commit()
    
    return success_response(message='岗位修改成功')

@positions_bp.route('/api/admin/positions/<int:position_id>', methods=['DELETE'])
@jwt_required()
def delete_position(position_id):
    """删除岗位（管理员）"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if current_user.role != 'admin':
        return error_response('权限不足', 403)
    
    position = Position.query.get(position_id)
    if not position:
        return error_response('岗位不存在', 404)
    
    # 检查是否有用户使用该岗位
    users_with_position = User.query.filter_by(position_id=position_id).count()
    if users_with_position > 0:
        return error_response('该岗位仍有用户在使用，无法删除', 400)
    
    db.session.delete(position)
    db.session.commit()
    
    return success_response(message='岗位删除成功')