import re
from flask import request
from flask_restful import Resource, reqparse
from flask_shop.user import user_bp, user_api
from flask_shop import models, db
from flask_shop.utils.token import generate_token, login_required
from flask_shop.utils.permission import permission_required


# 首页测试
@user_bp.route('/')
def index():
    return 'Hello User!!'


# 登录
@user_bp.route('/login/', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return {'status': 400, 'msg': '请求参数错误'}

    name = data.get('name')
    pwd = data.get('pwd')

    if not all([name, pwd]):
        return {'status': 400, 'msg': '用户名或密码不能为空'}

    user = models.User.query.filter(models.User.name == name).first()
    if not user:
        return {'status': 400, 'msg': '用户名或密码错误'}

    if user.check_password(pwd):
        token = generate_token({'id': user.id})
        return {'status': 200, 'msg': '登录成功', 'data': {'token': token}}

    return {'status': 400, 'msg': '用户名或密码错误'}


# 用户列表 / 新增用户
class Users(Resource):
    @permission_required('/user_list')
    def get(self):
        parser = reqparse.RequestParser()
        parser.add_argument('pnum', type=int, default=1, location='args')
        parser.add_argument('psize', type=int, default=2, location='args')
        parser.add_argument('name', type=str, location='args')
        args = parser.parse_args()

        pnum = args.get('pnum') or 1
        psize = args.get('psize') or 2
        name = args.get('name')

        if pnum < 1:
            pnum = 1
        if psize < 1 or psize > 100:
            psize = 2

        if name:
            user_list = models.User.query.filter(
                models.User.name.contains(name)
            ).paginate(page=pnum, per_page=psize, error_out=False)
        else:
            user_list = models.User.query.paginate(page=pnum, per_page=psize, error_out=False)

        data = {
            'total': user_list.total,
            'pnum': pnum,
            'data': [u.to_dict() for u in user_list.items]
        }
        return {'status': 200, 'msg': '获取用户列表成功', 'data': data}
    @permission_required('/user_list')
    def post(self):
        data = request.get_json()
        if not data:
            return {'status': 400, 'msg': '请求参数错误'}

        name = data.get('name')
        pwd = data.get('pwd')
        real_pwd = data.get('real_pwd')
        phone = data.get('phone')
        email = data.get('email')
        nick_name = data.get('nick_name')

        if not all([name, pwd, real_pwd]):
            return {'status': 400, 'msg': '参数不完整'}

        if pwd != real_pwd:
            return {'status': 400, 'msg': '两次密码不一致'}

        if len(name) < 2:
            return {'status': 400, 'msg': '用户名长度不合法'}

        if not phone or not re.match(r'^1[3-9]\d{9}$', phone):
            return {'status': 400, 'msg': '手机号不合法'}

        if not email or not re.match(r'^[a-zA-Z0-9_-]+@[a-zA-Z0-9_-]+(\.[a-zA-Z0-9_-]+)+$', email):
            return {'status': 400, 'msg': '邮箱不合法'}
        # 接受角色ID信息
        role_id = request.get_json().get('role_id')
        # 用户名查重
        try:
            user = models.User.query.filter(models.User.name == name).first()
            # 判断用户名是否存在
            if user:
                return {'status': 400, 'msg': '用户名已存在'}
        except Exception as e:
            print(e)
            return {'status': 500, 'msg': '查询失败'}
        # 创建用户对象
        # 判断是否传递了角色ID
        if role_id:
            user = models.User(
                name=name,
                password=pwd,
                phone=phone,
                email=email,
                nick_name=nick_name,
                role_id=role_id
            )
        else:
            user = models.User(
                name=name,
                password=pwd,
                phone=phone,
                email=email,
                nick_name=nick_name
                )

        # 保存到数据库
        db.session.add(user)
        db.session.commit()
        return {'status': 200, 'msg': '注册成功'}

user_api.add_resource(Users, '/users/')

def int_or_none(value):
    """把空字符串/null 都当 None，避免 int('') 炸掉"""
    if value in (None, "", "null"):
        return None
    return int(value)

# 单个用户：查询 / 修改 / 删除
class User(Resource):
    @permission_required('/user_list')
    def get(self, id):
        user = db.session.get(models.User,id)
        if user:
            return {'status': 200, 'msg': '查询成功', 'data': user.to_dict()}
        return {'status': 404, 'msg': '用户不存在'}, 404
    @permission_required('/user_list')
    def put(self, id):
        try:
            user = db.session.get(models.User,id)
            if not user:
                return {'status': 404, 'msg': '用户不存在'}, 404
            # 创建RequestParser对象，用来接收数据
            parser = reqparse.RequestParser()
            parser.add_argument('nick_name', type=str, location='json')
            parser.add_argument('phone', type=str, location='json')
            parser.add_argument('email', type=str, location='json')
            # 增加角色ID
            parser.add_argument('role_id',type=int_or_none, location='json')
            # 解析参数
            args = parser.parse_args()
            if args.get('nick_name') is not None:
                user.nick_name = args.get('nick_name')
            if args.get('phone') is not None:
                user.phone = args.get('phone')
            if args.get('email') is not None:
                user.email = args.get('email')
            # 判断是否传递了角色ID
            if args.get('role_id') is None:
                return {'status': 400, 'msg': '请为用户指定角色'}
            else:
                user.role_id = args.get('role_id')
            db.session.commit()
            return {'status': 200, 'msg': '修改成功', 'data': user.to_dict()}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 400, 'msg': '修改失败'}, 400
    @permission_required('/user_list')
    def delete(self, id):
        try:
            user = db.session.get(models.User,id)
            if not user:
                return {'status': 404, 'msg': '用户不存在'}, 404

            db.session.delete(user)
            db.session.commit()
            return {'status': 200, 'msg': '删除成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 400, 'msg': '删除失败'}, 400


user_api.add_resource(User, '/user/<int:id>/')


# 登录验证测试
@user_bp.route('/test/')
@login_required
def test_login_required():
    return {'status': 200, 'msg': '验证成功'}


# 重置密码
@user_bp.route('/reset_pwd/<int:id>/', methods=['PUT'])
@permission_required('/user_list')
def reset_pwd(id):
    try:
        user = db.session.get(models.User,id)
        if not user:
            return {'status': 404, 'msg': '用户不存在'}, 404

        user.password = '123456'
        db.session.commit()
        return {'status': 200, 'msg': '重置密码成功,密码为123456'}
    except Exception as e:
        db.session.rollback()
        print(e)
        return {'status': 400, 'msg': '重置密码失败'}, 400

