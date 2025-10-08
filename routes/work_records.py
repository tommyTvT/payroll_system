from flask import Blueprint, request, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
import io
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment
from models.user import User
from models.work_record import WorkRecord
from utils.response import success_response, error_response, pagination_response
from utils.database import db

work_records_bp = Blueprint('work_records', __name__)

@work_records_bp.route('/api/work-records', methods=['POST'])
@jwt_required()
def create_work_record():
    """提交工作记录"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    data = request.get_json()
    if not data:
        return error_response('请求数据为空', 400)
    
    work_date_str = data.get('work_date')
    model_type = data.get('model_type')
    quantity = data.get('quantity')
    
    if not work_date_str or not model_type or not quantity:
        return error_response('工作日期、型号和数量不能为空', 400)
    
    try:
        work_date = datetime.strptime(work_date_str, '%Y-%m-%d').date()
    except ValueError:
        return error_response('日期格式错误，请使用YYYY-MM-DD格式', 400)
    
    # 检查是否已存在当天的记录
    existing_record = WorkRecord.query.filter_by(
        user_id=current_user_id, 
        work_date=work_date
    ).first()
    
    if existing_record:
        return error_response('该日期的工作记录已存在', 400)
    
    # 验证数量
    try:
        quantity = int(quantity)
        if quantity <= 0:
            return error_response('数量必须大于0', 400)
    except ValueError:
        return error_response('数量必须是整数', 400)
    
    work_record = WorkRecord(
        user_id=current_user_id,
        work_date=work_date,
        model_type=model_type,
        quantity=quantity
    )
    db.session.add(work_record)
    db.session.commit()
    
    return success_response(message='工作记录提交成功')

@work_records_bp.route('/api/work-records', methods=['GET'])
@jwt_required()
def get_work_records():
    """获取工作记录（分页和筛选）"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    # 获取分页参数
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 30, type=int)  # 默认每页30条
    
    # 获取筛选参数
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    user_id = request.args.get('user_id')
    
    # 如果没有指定日期范围，默认显示当月数据
    if not start_date and not end_date:
        today = datetime.now().date()
        start_date = today.replace(day=1).strftime('%Y-%m-%d')  # 当月第一天
        # 计算当月最后一天
        if today.month == 12:
            next_month = today.replace(year=today.year + 1, month=1, day=1)
        else:
            next_month = today.replace(month=today.month + 1, day=1)
        # 当月最后一天是下个月第一天减一天
        from datetime import timedelta
        end_date = (next_month - timedelta(days=1)).strftime('%Y-%m-%d')
    
    if current_user.role == 'admin':
        # 管理员可以查看所有记录，支持筛选
        records = WorkRecord.get_all_records(
            page=page, 
            per_page=per_page,
            start_date=start_date,
            end_date=end_date,
            user_id=user_id
        )
    else:
        # 员工只能查看自己的记录
        records = WorkRecord.get_user_records(
            current_user_id, page=page, per_page=per_page
        )
    
    record_list = []
    for record in records.items:
        record_data = record.to_dict()
        record_list.append(record_data)
    
    return pagination_response(record_list, records)

@work_records_bp.route('/api/work-records/export', methods=['GET'])
@jwt_required()
def export_work_records():
    """导出工作记录为Excel文件"""
    current_user_id = get_jwt_identity()
    current_user = User.query.get(int(current_user_id))
    
    if current_user.role != 'admin':
        return error_response('只有管理员可以导出数据', 403)
    
    # 获取月份参数
    month = request.args.get('month')
    if not month:
        return error_response('请选择月份', 400)
    
    try:
        # 解析月份参数（格式：YYYY-MM）
        year, month_num = map(int, month.split('-'))
        start_date = datetime(year, month_num, 1).date()
        if month_num == 12:
            end_date = datetime(year + 1, 1, 1).date()
        else:
            end_date = datetime(year, month_num + 1, 1).date()
    except (ValueError, IndexError):
        return error_response('月份格式错误，请使用YYYY-MM格式', 400)
    
    # 获取该月份的所有工作记录
    records = WorkRecord.query.filter(
        WorkRecord.work_date >= start_date,
        WorkRecord.work_date < end_date
    ).order_by(WorkRecord.user_id, WorkRecord.work_date).all()
    
    if not records:
        return error_response('该月份没有工作记录', 404)
    
    # 创建Excel工作簿
    wb = Workbook()
    
    # 按员工分组记录
    user_records = {}
    for record in records:
        user_id = record.user_id
        if user_id not in user_records:
            user_records[user_id] = []
        user_records[user_id].append(record)
    
    # 为每个员工创建一个sheet
    for user_id, records_list in user_records.items():
        user = User.query.get(user_id)
        position_name = user.position.name if user.position else '未分配岗位'
        sheet_name = f"{position_name}-{user.username}"
        
        # 限制sheet名称长度（Excel限制31个字符）
        if len(sheet_name) > 31:
            sheet_name = sheet_name[:31]
        
        ws = wb.create_sheet(title=sheet_name)
        
        # 添加表头
        headers = ['日期', '型号', '数量']
        ws.append(headers)
        
        # 设置表头样式
        for col in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=col)
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal='center')
        
        # 添加数据行
        for record in records_list:
            ws.append([
                record.work_date.strftime('%Y-%m-%d'),
                record.model_type,
                record.quantity
            ])
        
        # 设置列宽
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 10
    
    # 删除默认创建的sheet
    if 'Sheet' in wb.sheetnames:
        wb.remove(wb['Sheet'])
    
    # 将工作簿保存到内存中
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    # 生成文件名
    filename = f"{month}月工资表.xlsx"
    
    return send_file(
        output,
        as_attachment=True,
        download_name=filename,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )