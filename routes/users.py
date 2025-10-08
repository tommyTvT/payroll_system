from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from models.user import User
from models.position import Position
from models.work_record import WorkRecord
from utils.response import success_response, error_response, pagination_response
from utils.database import db

users_bp = Blueprint('users', __name__)

@users_bp.route('/api/admin/users', methods=['POST'])
@jwt_required()
def create_user():
    """创建用户（管理员）"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if current_user.role != 'admin':
        return error_response('权限不足', 403)
    
    data = request.get_json()
    if not data:
        return error_response('请求数据为空', 400)
    
    username = data.get('username')
    password = data.get('password')
    position_id = data.get('position_id')
    role = 'employee'  # 固定为员工角色
    
    if not username or not password:
        return error_response('用户名和密码不能为空', 400)
    
    if User.query.filter_by(username=username).first():
        return error_response('用户名已存在', 400)
    
    # 验证岗位是否存在
    if position_id:
        position = Position.query.get(position_id)
        if not position:
            return error_response('岗位不存在', 400)
    
    user = User(username=username, role=role, position_id=position_id)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    
    return success_response(message='用户创建成功')

@users_bp.route('/api/admin/users', methods=['GET'])
@jwt_required()
def get_users():
    """获取用户列表（管理员）"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if current_user.role != 'admin':
        return error_response('权限不足', 403)
    
    # 获取分页参数
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    
    # 查询员工用户（统一使用'employee'角色）
    users_query = User.query.filter(User.role == 'employee')
    users = users_query.order_by(User.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    
    user_list = []
    for user in users.items:
        user_list.append({
            'id': user.id,
            'username': user.username,
            'position': user.position.name if user.position else '未分配',
            'position_id': user.position_id,
            'created_at': user.created_at.isoformat()
        })
    
    return pagination_response(user_list, users)

@users_bp.route('/api/users/<int:user_id>', methods=['PUT'])
@jwt_required()
def update_user(user_id):
    """修改用户信息"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    target_user = User.query.get(user_id)
    
    if not target_user:
        return error_response('用户不存在', 404)
    
    # 权限检查：管理员可以修改任何用户，员工只能修改自己
    if current_user.role != 'admin' and current_user.id != user_id:
        return error_response('权限不足', 403)
    
    data = request.get_json()
    if not data:
        return error_response('请求数据为空', 400)
    
    # 更新用户名
    if 'username' in data:
        new_username = data['username'].strip()
        if not new_username:
            return error_response('用户名不能为空', 400)
        
        existing_user = User.query.filter(
            User.username == new_username, 
            User.id != user_id
        ).first()
        if existing_user:
            return error_response('用户名已存在', 400)
        
        target_user.username = new_username
    
    # 更新密码
    if 'password' in data:
        new_password = data['password']
        if not new_password:
            return error_response('密码不能为空', 400)
        target_user.set_password(new_password)
    
    # 管理员可以更新岗位（员工不能修改岗位）
    if 'position_id' in data and current_user.role == 'admin':
        position_id = data['position_id']
        if position_id:
            position = Position.query.get(position_id)
            if not position:
                return error_response('岗位不存在', 400)
            target_user.position_id = position_id
        else:
            target_user.position_id = None
    
    db.session.commit()
    return success_response(message='用户信息更新成功')

@users_bp.route('/api/admin/users/<int:user_id>', methods=['DELETE'])
@jwt_required()
def delete_user(user_id):
    """删除用户（管理员）"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if current_user.role != 'admin':
        return error_response('权限不足', 403)
    
    # 不能删除自己
    if current_user.id == user_id:
        return error_response('不能删除自己的账户', 400)
    
    target_user = User.query.get(user_id)
    if not target_user:
        return error_response('用户不存在', 404)
    
    # 删除用户相关的工作记录
    WorkRecord.query.filter_by(user_id=user_id).delete()
    
    # 删除用户
    db.session.delete(target_user)
    db.session.commit()
    
    return success_response(message='用户删除成功')