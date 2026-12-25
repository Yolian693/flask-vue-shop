from flask import Blueprint
from flask_restful import Api

# 创建蓝图
menu_bp = Blueprint('menu', __name__, url_prefix='/menu')
# 绑定 restful Api
menu_api = Api(menu_bp)

# 视图放在后面导入，避免循环导入
from . import views
