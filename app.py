import os
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, DateTimeField, TextAreaField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from datetime import datetime, timezone
import plotly.express as px
import pandas as pd
from flask_caching import Cache
import os

from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 初始化Flask应用
app = Flask(__name__)

# 初始化缓存
cache = Cache(app, config={
    'CACHE_TYPE': 'simple',
    'CACHE_DEFAULT_TIMEOUT': 300
})
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_key_for_development_only')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///test_system.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# 优化SQLite并发配置
app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
    'pool_size': 10,
    'max_overflow': 20,
    'pool_timeout': 30,
    'pool_recycle': 1800,
    'connect_args': {
        'timeout': 15,
        'check_same_thread': False
    }
}

# 初始化扩展
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

# 导入并初始化数据库
from models import init_db, get_models
db = init_db(app)

# 延迟导入模型 - 确保在数据库初始化后才导入
User, TestRecord, Mark = get_models()

# 导入表单
from forms.forms import RegistrationForm, LoginForm, RecordForm, MarkForm

# 用户加载函数
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

@app.context_processor
def inject_now():
    return {'now': datetime.now(timezone.utc)}

# 导入并注册auth蓝图
import routes.auth
app.register_blueprint(routes.auth.auth)

# 导入并注册records蓝图
import routes.records
app.register_blueprint(routes.records.records)

# 导入并注册marks蓝图
import routes.marks
app.register_blueprint(routes.marks.marks)

# 导入并注册admin蓝图
import routes.admin
app.register_blueprint(routes.admin.admin)

# 导入并注册search蓝图
import routes.search
app.register_blueprint(routes.search.search)

# 创建数据库表 - 此代码会在应用启动时自动创建所有定义的模型表
# 注意：这只是开发和测试时的快速方法，生产环境建议使用Flask-Migrate进行数据库迁移
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    # 生产环境禁用debug模式，启用多线程
    app.run(debug=False, host='0.0.0.0', port=5000, threaded=True)