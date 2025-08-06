from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, SelectField, DateTimeField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError
from datetime import datetime

class LoginForm(FlaskForm):
    email = StringField('邮箱', validators=[DataRequired(), Email()])
    password = PasswordField('密码', validators=[DataRequired()])
    submit = SubmitField('登录')

class RegistrationForm(FlaskForm):
    username = StringField('用户名', validators=[DataRequired(), Length(min=2, max=20)])
    email = StringField('邮箱', validators=[DataRequired(), Email()])
    password = PasswordField('密码', validators=[DataRequired()])
    confirm_password = PasswordField('确认密码', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('注册')

class RecordForm(FlaskForm):
    serial_number = StringField('序号', validators=[DataRequired()])
    test_item = StringField('测试项目', validators=[DataRequired()])
    test_result = SelectField('测试结果', choices=[('success', '成功'), ('failure', '失败')], validators=[DataRequired()])
    test_time = DateTimeField('测试时间', validators=[DataRequired()], format='%Y-%m-%d %H:%M:%S')
    received_data = TextAreaField('接收数据', validators=[DataRequired()])
    submit = SubmitField('保存')

class MarkForm(FlaskForm):
    content = TextAreaField('标记内容', validators=[DataRequired()])
    submit = SubmitField('保存')