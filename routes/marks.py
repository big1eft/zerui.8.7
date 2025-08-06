from flask import render_template, url_for, flash, redirect, request
from flask_login import login_required, current_user
from flask import request
from flask import Blueprint

# 创建marks蓝图
marks = Blueprint('marks', __name__)
from models import db, Mark, TestRecord
from forms.forms import MarkForm

@marks.route('/record/<int:record_id>/mark/new', methods=['GET', 'POST'])
@login_required
def new_mark(record_id):
    record = TestRecord.query.get_or_404(record_id)
    form = MarkForm()
    if form.validate_on_submit():
        mark = Mark(content=form.content.data, user_id=current_user.id, record_id=record_id)
        db.session.add(mark)
        db.session.commit()
        flash('标记已添加', 'success')
        return redirect(url_for('records.record_detail', record_id=record_id))
    return render_template('edit_mark.html', title='添加标记',
                          form=form, legend='添加不合格标记')

@marks.route('/mark/<int:mark_id>/update', methods=['GET', 'POST'])
@login_required
def update_mark(mark_id):
    mark = Mark.query.get_or_404(mark_id)
    # 只有标记创建者或管理员可以编辑
    if mark.author != current_user and not current_user.is_admin:
        flash('没有权限编辑此标记', 'danger')
        return redirect(url_for('records.record_detail', record_id=mark.record_id))

    form = MarkForm()
    if form.validate_on_submit():
        mark.content = form.content.data
        db.session.commit()
        flash('标记已更新', 'success')
        return redirect(url_for('records.record_detail', record_id=mark.record_id))
    elif request.method == 'GET':
        form.content.data = mark.content
    return render_template('edit_mark.html', title='编辑标记',
                          form=form, legend='编辑不合格标记', mark=mark)

@marks.route('/mark/<int:mark_id>/delete', methods=['POST'])
@login_required
def delete_mark(mark_id):
    mark = Mark.query.get_or_404(mark_id)
    # 只有标记创建者或管理员可以删除
    if mark.author != current_user and not current_user.is_admin:
        flash('没有权限删除此标记', 'danger')
        return redirect(url_for('records.record_detail', record_id=mark.record_id))

    record_id = mark.record_id
    db.session.delete(mark)
    db.session.commit()
    flash('标记已删除', 'success')
    return redirect(url_for('records.record_detail', record_id=record_id))