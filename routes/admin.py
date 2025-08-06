from flask import render_template, url_for, flash, redirect, request
from flask_login import login_required, current_user
from flask import Blueprint

# 创建admin蓝图
admin = Blueprint('admin', __name__)
from models import db, User

@admin.route('/admin/users')
@login_required
def admin_users():
    if not current_user.is_admin:
        flash('没有管理员权限，无法访问此页面', 'danger')
        return redirect(url_for('records.dashboard'))
    users = User.query.all()
    return render_template('admin_users.html', title='用户管理', users=users)

@admin.route('/admin/user/<int:user_id>/toggle', methods=['POST'])
@login_required
def toggle_admin(user_id):
    if not current_user.is_admin:
        flash('没有管理员权限，无法执行此操作', 'danger')
        return redirect(url_for('records.dashboard'))

    # 防止取消自己的管理员权限
    if user_id == current_user.id:
        flash('不能修改自己的管理员权限', 'danger')
        return redirect(url_for('admin.admin_users'))

    # 确保至少保留一个管理员
    admin_count = User.query.filter_by(is_admin=True).count()
    user = User.query.get_or_404(user_id)
    if user.is_admin and admin_count <= 1:
        flash('至少需要保留一个管理员账户', 'danger')
        return redirect(url_for('admin.admin_users'))

    user.is_admin = not user.is_admin
    db.session.commit()
    status = '授予' if user.is_admin else '撤销'
    flash(f'{status}管理员权限成功', 'success')
    return redirect(url_for('admin.admin_users'))

@admin.route('/admin/user/<int:user_id>/delete', methods=['POST'])
@login_required
def delete_user(user_id):
    if not current_user.is_admin:
        flash('没有管理员权限，无法执行此操作', 'danger')
        return redirect(url_for('records.dashboard'))

    # 防止删除自己
    if user_id == current_user.id:
        flash('不能删除自己的账户', 'danger')
        return redirect(url_for('admin.admin_users'))

    # 确保至少保留一个管理员
    user = User.query.get_or_404(user_id)
    if user.is_admin:
        admin_count = User.query.filter_by(is_admin=True).count()
        if admin_count <= 1:
            flash('至少需要保留一个管理员账户', 'danger')
            return redirect(url_for('admin.admin_users'))

    db.session.delete(user)
    db.session.commit()
    flash('用户已删除', 'success')
    return redirect(url_for('admin.admin_users'))