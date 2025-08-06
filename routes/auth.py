from flask import render_template, url_for, flash, redirect, request
from flask_login import login_user, login_required, logout_user, current_user
from flask import Blueprint, redirect, request, flash, url_for

# 创建auth蓝图
auth = Blueprint('auth', __name__)

from models import db, User
from forms.forms import LoginForm, RegistrationForm

# 延迟导入bcrypt

@auth.route('/login', methods=['GET', 'POST'])
def login():
    # 允许管理员访问注册页面
    if current_user.is_authenticated and not current_user.is_admin:
        return redirect(url_for('records.dashboard'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        # 延迟导入bcrypt
        from app import bcrypt
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('records.dashboard'))
        else:
            flash('登录失败，请检查邮箱和密码', 'danger')

    return render_template('login.html', title='登录', form=form)

@auth.route('/register', methods=['GET', 'POST'])
def register():
    # 允许管理员访问注册页面
    if current_user.is_authenticated and not current_user.is_admin:
        return redirect(url_for('records.dashboard'))

    form = RegistrationForm()
    if form.validate_on_submit():
        # 延迟导入bcrypt
        from app import bcrypt
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode('utf-8')
        user = User(username=form.username.data, email=form.email.data, password=hashed_password)
        # 第一个注册用户成为管理员
        if User.query.count() == 0:
            user.is_admin = True
        db.session.add(user)
        db.session.commit()
        flash('注册成功！', 'success')
        if user.is_admin:
            # 登录新创建的管理员用户
            login_user(user)
            return redirect(url_for('admin.admin_users'))
        else:
            return redirect(url_for('auth.login'))

    return render_template('register.html', title='注册', form=form)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('records.home'))