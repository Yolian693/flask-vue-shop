from flask import Flask
from flask_sqlalchemy import SQLAlchemy

from config import config_map

# 先单独创建 db 对象，不绑定 app
db = SQLAlchemy()

def create_app(config_name):
    # 创建 Flask 实例
    app = Flask(__name__)
    # 根据名字拿到对应的配置（开发/测试/生产）
    Config = config_map.get(config_name)
    # 加载配置
    app.config.from_object(Config)
    # 绑定 app 和 db
    db.init_app(app)

    # 注册蓝图
    from flask_shop.user import user_bp
    app.register_blueprint(user_bp)

    # 获取menu蓝图对象
    from flask_shop.menu import menu_bp
    # 注册蓝图
    app.register_blueprint(menu_bp)

    # 获取role蓝图对象
    from flask_shop.role import role_bp
    # 注册蓝图
    app.register_blueprint(role_bp)

    # 获取category蓝图对象
    from flask_shop.category import cate_bp
    # 注册蓝图
    app.register_blueprint(cate_bp)

    # 获取attribute蓝图对象
    from flask_shop.attribute import attr_bp
    # 注册蓝图
    app.register_blueprint(attr_bp)

    # 获取product蓝图对象
    from flask_shop.product import product_bp
    # 注册蓝图
    app.register_blueprint(product_bp)

    # 获取order蓝图对象
    from flask_shop.order import order_bp
    # 注册蓝图
    app.register_blueprint(order_bp)

    return app

