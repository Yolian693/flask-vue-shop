import os
from dotenv import load_dotenv

# 读取 flask-shop/.env（该文件已被 .gitignore 排除，不会上传）
# 放在最前面，下面 os.getenv 才拿得到值
load_dotenv()


class Config:
    # 设置参数：优先读环境变量，读不到才用默认值
    MYSQL_DIALECT = 'mysql'
    MYSQL_DRIVER = 'pymysql'
    MYSQL_USERNAME = os.getenv('MYSQL_USERNAME', 'root')
    MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
    MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
    MYSQL_PORT = os.getenv('MYSQL_PORT', '3306')
    MYSQL_DB = os.getenv('MYSQL_DB', 'flask_shop')
    MYSQL_CHARSET = 'utf8mb4'

    SQLALCHEMY_DATABASE_URI = (
        f'{MYSQL_DIALECT}+{MYSQL_DRIVER}://{MYSQL_USERNAME}:{MYSQL_PASSWORD}@'
        f'{MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DB}?charset={MYSQL_CHARSET}'
    )

    # 数据盐：开发环境默认值只用于本地跑；生产必须从环境变量注入
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-only-secret-key-change-in-production')

    # 设置JSON数据不使用ASCII编码
    JSON_AS_ASCII = False
    RESTFUL_JSON = {'ensure_ascii': False}
    # 设置token的过期时间,秒为单位
    JWT_EXPIRATION_DELTA = 60*60*24
    # 设置可以上传的图片类型
    ALLOWED_EXTENSIONS = ['jpg', 'jpeg', 'png', 'gif']
    # 获取当前项目的根路径
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    # 设置图片上传的路径
    UPLOAD_FOLDER = os.path.join(BASE_DIR,'flask_shop',
'static/upload')




class DevelopmentConfig(Config):
    # 开发环境
    DEBUG = True

class ProductionConfig(Config):
    # 生产环境
    DEBUG = False

class TestingConfig(Config):
    pass


config_map = {'development':DevelopmentConfig, 'production':ProductionConfig, 'testing':TestingConfig}
