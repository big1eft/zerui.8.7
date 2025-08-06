from flask import render_template, url_for, flash, redirect, request
from flask_login import login_required, current_user
from datetime import datetime
from flask import Blueprint

# 创建records蓝图
records = Blueprint('records', __name__)

from models import db, TestRecord, Mark
from forms.forms import RecordForm, MarkForm
from flask import current_app

# 使用current_app访问cache
# cache = current_app.cache

@records.route('/')
@records.route('/home')
@login_required
def home():
    records = TestRecord.query.order_by(TestRecord.test_time.desc()).limit(10).all()
    return render_template('home.html', title='首页', records=records)

@records.route('/dashboard')
@login_required
def dashboard():
    # 使用current_app访问cache
    from app import cache
    total_records = TestRecord.query.count()
    success_count = TestRecord.query.filter_by(test_result='success').count()
    failure_count = TestRecord.query.filter_by(test_result='failure').count()
    marked_count = TestRecord.query.join(Mark).filter(TestRecord.test_result == 'success').count()
    # 计算未被标记的成功记录数量
    unmarked_success_count = success_count - marked_count
    marked_records = TestRecord.query.join(Mark).filter(TestRecord.test_result == 'success').all()
    marked_ids = [mr.id for mr in marked_records]

    return render_template('dashboard.html', title='仪表盘',
                          total=total_records, success=unmarked_success_count,
                          failure=failure_count, marked=marked_count,
                          marked_ids=marked_ids)

@records.route('/record/new', methods=['GET', 'POST'])
@login_required
def new_record():
    if not current_user.is_admin:
        flash('没有权限添加测试记录', 'danger')
        return redirect(url_for('records.home'))

    form = RecordForm()
    if form.validate_on_submit():
        # 检查序号唯一性
        existing_record = TestRecord.query.filter_by(serial_number=form.serial_number.data).first()
        if existing_record:
            flash('该序号已存在，请使用其他序号', 'danger')
            return redirect(url_for('records.new_record'))

        record = TestRecord(
            serial_number=form.serial_number.data,
            test_item=form.test_item.data,
            test_result=form.test_result.data,
            test_time=form.test_time.data,
            received_data=form.received_data.data
        )
        db.session.add(record)
        db.session.commit()
        flash('测试记录已创建', 'success')
        return redirect(url_for('records.home'))

    return render_template('add_record.html', title='添加记录',
                          form=form, legend='添加测试记录')

@records.route('/record/<int:record_id>')
@login_required
def record_detail(record_id):
    record = TestRecord.query.get_or_404(record_id)
    marks = Mark.query.filter_by(record_id=record_id).all()
    mark_form = MarkForm()
    return render_template('record_detail.html', title='记录详情',
                          record=record, marks=marks, mark_form=mark_form)

@records.route('/record/<int:record_id>/update', methods=['GET', 'POST'])
@login_required
def update_record(record_id):
    record = TestRecord.query.get_or_404(record_id)
    if not current_user.is_admin:
        flash('没有权限编辑测试记录', 'danger')
        return redirect(url_for('records.record_detail', record_id=record_id))

    form = RecordForm()
    if form.validate_on_submit():
        # 检查序号唯一性（允许与自身序号相同）
        existing_record = TestRecord.query.filter(
            TestRecord.serial_number == form.serial_number.data,
            TestRecord.id != record_id
        ).first()
        if existing_record:
            flash('该序号已存在，请使用其他序号', 'danger')
            return redirect(url_for('records.update_record', record_id=record_id))

        record.serial_number = form.serial_number.data
        record.test_item = form.test_item.data
        record.test_result = form.test_result.data
        record.test_time = form.test_time.data
        record.received_data = form.received_data.data
        db.session.commit()
        flash('测试记录已更新', 'success')
        return redirect(url_for('records.record_detail', record_id=record_id))
    elif request.method == 'GET':
        form.serial_number.data = record.serial_number
        form.test_item.data = record.test_item
        form.test_result.data = record.test_result
        form.test_time.data = record.test_time
        form.received_data.data = record.received_data

    return render_template('add_record.html', title='更新记录',
                          form=form, legend='更新测试记录')

@records.route('/record/<int:record_id>/delete', methods=['POST'])
@login_required
def delete_record(record_id):
    record = TestRecord.query.get_or_404(record_id)
    if not current_user.is_admin:
        flash('没有权限删除测试记录', 'danger')
        return redirect(url_for('records.record_detail', record_id=record_id))

    db.session.delete(record)
    db.session.commit()
    flash('测试记录已删除', 'success')
    return redirect(url_for('records.home'))