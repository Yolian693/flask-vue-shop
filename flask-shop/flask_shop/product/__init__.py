from flask import Blueprint
from flask_restful import Api

# 创建商品蓝图
product_bp = Blueprint('product', __name__)
# 创建 RESTful Api，绑定到蓝图
product_api = Api(product_bp)

# 最后导入 views，让视图注册路由
from . import views