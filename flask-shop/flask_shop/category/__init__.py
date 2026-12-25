from flask import Blueprint
from flask_restful import Api

# 创建分类蓝图
cate_bp = Blueprint('category', __name__)
# 创建 RESTful API 对象，绑定到蓝图
cate_api = Api(cate_bp)


from . import views