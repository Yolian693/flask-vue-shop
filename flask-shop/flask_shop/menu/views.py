from flask_restful import Resource
from flask import request
from flask_shop.menu import menu_api
from flask_shop import models, db
from flask_shop.utils.token import verify_token, login_required

class Menus(Resource):
    def get(self):
        # type_=tree 返回树形（一级带 children），否则返回扁平列表
        type_ = request.args.get('type_', 'list')

        if type_ == 'tree':
            menu_list = models.Menu.query.filter(models.Menu.level == 1).all()
            menu_data = [m.to_dict_tree() for m in menu_list]
        else:
            menu_list = models.Menu.query.order_by(models.Menu.id).all()
            menu_data = [m.to_dict_list() for m in menu_list]

        return {'status': 200, 'msg': '获取菜单成功', 'data': menu_data}


menu_api.add_resource(Menus, '/menus/')


class UserMenus(Resource):
    """返回"当前登录用户"有权限的菜单树（按角色过滤）"""

    @login_required
    def get(self):
        # 从请求头 token 里解析出用户 id（login 时写进去的是 {'id': user.id}）
        payload = verify_token(request.headers.get('token')) or {}
        user = db.session.get(models.User,payload.get('id'))

        if not user:
            return {'status': 401, 'msg': '用户不存在'}, 401

        if not user.role:
            # 没角色 = 没有任何菜单，返回空数组，前端侧边栏什么都不显示
            return {'status': 200, 'msg': '该账号未分配角色', 'data': []}

        # 该角色拥有的所有菜单 id
        role_menu_ids = {m.id for m in user.role.menus}

        data = []
        # 只看一级菜单，按 id 排序（前端侧边栏图标是按 id 映射的，顺序要稳）
        level1 = sorted(
            [m for m in user.role.menus if m.level == 1],
            key=lambda m: m.id,
        )

        for m in level1:
            item = m.to_dict_list()
            # 关键：children 也要按角色过滤，不能直接用 to_dict_tree()
            item['children'] = [
                c.to_dict_list()
                for c in sorted(m.children, key=lambda c: c.id)
                if c.id in role_menu_ids
            ]
            data.append(item)

        return {'status': 200, 'msg': '获取菜单成功', 'data': data}


menu_api.add_resource(UserMenus, '/user_menus/')

