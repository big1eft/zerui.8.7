from flask import render_template, request
from flask_login import login_required
from datetime import datetime
from flask import Blueprint

# 创建search蓝图
search = Blueprint('search', __name__)
from models import TestRecord

@search.route('/search')
@login_required
def search_records():
    # 获取搜索参数
    serial_number = request.args.get('serial_number')
    test_item = request.args.get('test_item')
    test_result = request.args.get('test_result')
    start_time = request.args.get('start_time')
    end_time = request.args.get('end_time')

    # 构建查询
    query = TestRecord.query

    if serial_number:
        query = query.filter(TestRecord.serial_number == serial_number)
    if test_item:
        query = query.filter(TestRecord.test_item == test_item)
    if test_result:
        query = query.filter(TestRecord.test_result == test_result)
    if start_time:
        try:
            # 支持带时间和不带时间的日期格式
            try:
                start_time = start_time.replace(' ', 'T')
                start_date = datetime.strptime(start_time, '%Y-%m-%dT%H:%M')
            except ValueError:
                start_time = start_time.replace(' ', 'T')
                start_date = datetime.strptime(start_time, '%Y-%m-%d')
            query = query.filter(TestRecord.test_time >= start_date)
        except ValueError:
            pass
    if end_time:
        try:
            # 支持带时间和不带时间的日期格式
            try:
                end_time = end_time.replace(' ', 'T')
                end_date = datetime.strptime(end_time, '%Y-%m-%dT%H:%M')
            except ValueError:
                end_time = end_time.replace(' ', 'T')
                end_date = datetime.strptime(end_time, '%Y-%m-%d')
            # 添加一天以包含结束日期的所有时间
            # 仅当未提供时间部分时才设置为当天结束时间
            if end_date.hour == 0 and end_date.minute == 0 and end_date.second == 0:
                end_date = datetime(end_date.year, end_date.month, end_date.day, 23, 59, 59)
            query = query.filter(TestRecord.test_time <= end_date)
        except ValueError:
            pass

    # 按测试时间降序排序
    records = query.order_by(TestRecord.test_time.desc()).all()

    return render_template('search.html', title='搜索结果', records=records)