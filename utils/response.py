from flask import jsonify

def success_response(data=None, message="操作成功"):
    """成功响应"""
    response = {'success': True, 'message': message}
    if data is not None:
        response.update(data)
    return jsonify(response)

def error_response(message="操作失败", status_code=400):
    """错误响应"""
    return jsonify({'success': False, 'message': message}), status_code

def pagination_response(data, pagination_info):
    """分页响应"""
    return success_response({
        'data': data,
        'pagination': {
            'page': pagination_info.page,
            'per_page': pagination_info.per_page,
            'total': pagination_info.total,
            'pages': pagination_info.pages
        }
    })