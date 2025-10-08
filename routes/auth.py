from flask import Blueprint, request
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from models.user import User
from utils.response import success_response, error_response
from utils.database import db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/api/login', methods=['POST'])
def login():
    """用户登录"""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    is_admin = data.get('isAdmin', False)
    
    if not username or not password:
        return error_response('用户名和密码不能为空')
    
    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        # 检查角色权限
        if is_admin and user.role != 'admin':
            return error_response('该用户不是管理员', 403)
        if not is_admin and user.role == 'admin':
            return error_response('请使用管理员登录选项', 403)
        
        access_token = create_access_token(identity=str(user.id))
        return success_response({
            'token': access_token,
            'user': user.to_dict()
        })
    
    return error_response('用户名或密码错误', 401)

@auth_bp.route('/api/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """获取当前用户信息"""
    current_user_id = get_jwt_identity()
    user = User.query.get(int(current_user_id))
    
    if not user:
        return error_response('用户不存在', 404)
    
    return success_response({'user': user.to_dict()})