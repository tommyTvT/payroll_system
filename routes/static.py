from flask import Blueprint, send_from_directory
import os

static_bp = Blueprint('static', __name__)

@static_bp.route('/')
def index():
    """首页 - 提供前端页面"""
    return send_from_directory(os.path.join(os.getcwd(), 'frontend'), 'index.html')

@static_bp.route('/<path:path>')
def serve_static(path):
    """静态文件服务"""
    return send_from_directory(os.path.join(os.getcwd(), 'frontend'), path)