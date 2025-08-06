# 延迟导入机制，避免循环导入
from flask_sqlalchemy import SQLAlchemy

db = None

# 初始化数据库

def init_db(app):
    global db
    db = SQLAlchemy(app)
    # 导入所有模型以便在应用中使用
    import models.user
    import models.test_record
    import models.mark
    return db

# 惰性导出模型
# 这些模型会在init_db被调用后才真正导入
User = None
TestRecord = None
Mark = None

# 提供一个函数来获取模型
def get_models():
    global User, TestRecord, Mark
    from .user import User
    from .test_record import TestRecord
    from .mark import Mark
    return User, TestRecord, Mark