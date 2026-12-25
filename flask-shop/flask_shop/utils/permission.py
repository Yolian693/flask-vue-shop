"""
接口级权限校验：根据当前用户角色拥有的菜单，判断能否访问某个接口

为什么单独一个文件：
    token.py 负责"你是谁"（认证），这里负责"你能干什么"（授权）。
    两者分开，以后要加"接口权限表""按钮级权限"也在这里扩展，不会污染 token 逻辑。

使用方式：
    from flask_shop.utils.permission import permission_required

    class Users(Resource):
        @permission_required('/user_list')
        def get(self):
            ...
"""

from functools import wraps

from flask import request


def _current_user():
    """从请求头 token 里解析出当前用户，失败返回 None

    注意：models 采用"函数内导入"，避免和 flask_shop/__init__.py 形成循环导入。
    （__init__ 注册蓝图 → views 导入 permission → 若这里顶层导入 models，
      models 又会回头导入 flask_shop 里尚未初始化完的对象）
    """
    from flask_shop import models, db
    from flask_shop.utils.token import verify_token

    payload = verify_token(request.headers.get('token')) or {}
    uid = payload.get('id')
    if not uid:
        return None
    return db.session.get(models.User,uid)


def permission_required(menu_path, super_role_id=1):
    """要求当前用户的角色拥有 menu_path 这个菜单（即 t_menus.path）

    :param menu_path: 菜单路径，如 '/user_list'，与 t_menus.path 一致
    :param super_role_id: 超级管理员角色 id，直接放行（默认 1）
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(*args, **kwargs):
            user = _current_user()

            # 没登录 / token 失效
            if not user:
                return {'status': 401, 'msg': 'token无效'}, 401

            # 没角色：没有任何权限
            if not user.role:
                return {'status': 403, 'msg': '该账号未分配角色，无任何权限'}, 403

            # 超级管理员：全放行
            if user.role.id == super_role_id:
                return view_func(*args, **kwargs)

            # 普通角色：看菜单路径是否在授权列表里
            allowed_paths = {m.path for m in user.role.menus if m.path}
            # 允许传单个字符串，也允许传多条路径（共用接口用得上）
            if isinstance(menu_path, str):
                required_paths = {menu_path}
            else:
                required_paths = set(menu_path)
            # 命中任意一条即可
            if not (required_paths & allowed_paths):
                return {
                    'status': 403,
                    'msg': f'无权限访问：{"/".join(sorted(required_paths))}',
                }, 403
            return view_func(*args, **kwargs)
        return wrapper
    return decorator
