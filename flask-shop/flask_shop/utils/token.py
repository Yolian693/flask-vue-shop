import time
import jwt
from flask import current_app, request
from functools import wraps


def generate_token(data):
    data.update({'exp':time.time()+current_app.config['JWT_EXPIRATION_DELTA']})
    token = jwt.encode(data, current_app.config['SECRET_KEY'], algorithm='HS256')
    return token

def verify_token(token):
    try:
        data = jwt.decode(token,current_app.config['SECRET_KEY'],algorithms=['HS256'])
    except Exception as e:
        return None
    return data


def login_required(view_func):
    @wraps(view_func)
    def verify_token_info(*args, **kwargs):
        # 获取用户传递来的token
        token = request.headers.get('token')
        # 解析token
        if verify_token(token):
            return view_func(*args, **kwargs)
        else:
            # 带上真正的 HTTP 401，前端拦截器才认得出"该重新登录了"
            return {'status': 401, 'msg': 'token无效'}, 401
    return verify_token_info