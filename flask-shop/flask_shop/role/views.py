from flask_restful import Resource, reqparse
from flask_shop import models, db
from flask_shop.role import role_api
from flask import request
from flask_shop.utils.permission import permission_required


class Roles(Resource):
    @permission_required('/author_list')
    def get(self):
        '''获取角色列表'''
        try:
            roles = models.Role.query.all()
            role_list = [role.to_dict() for role in roles]
            return {'status': 200, 'msg': '获取角色列表成功', 'data': role_list}
        except Exception as e:
            print(e)
            return {'status': 500, 'msg': '获取角色列表失败'}
    @permission_required('/author_list')
    def post(self):
        '''添加角色'''
        try:
            data = request.get_json()
            if not data:
                return {'status': 400, 'msg': '请求参数错误'}
            name = data.get('name')
            desc = data.get('desc')
            if not name:
                return {'status': 400, 'msg': '角色名称不能为空'}
            existing_role = models.Role.query.filter_by(name=name).first()
            if existing_role:
                return {'status': 400, 'msg': '角色名称已存在'}
            role = models.Role(name=name, desc=desc)
            db.session.add(role)
            db.session.commit()
            return {'status': 200, 'msg': '添加角色成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '添加角色失败'}


role_api.add_resource(Roles, '/roles/')


class Role(Resource):
    @permission_required('/author_list')
    def delete(self, id):
        '''删除角色：先检查是否还有账号在使用'''
        try:
            role = db.session.get(models.Role,id)
            if not role:
                return {'status': 404, 'msg': '角色不存在'}

            # 统计该角色下的账号数量
            user_count = models.User.query.filter_by(role_id=id).count()
            if user_count > 0:
                return {
                    'status': 400,
                    'msg': f'该角色下还有 {user_count} 个账号，请先解绑再删除',
                }

            db.session.delete(role)
            db.session.commit()
            return {'status': 200, 'msg': '删除角色成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '删除角色失败'}
    @permission_required('/author_list')
    def put(self, id):
        '''修改角色'''
        try:
            role = db.session.get(models.Role,id)
            if not role:
                return {'status': 404, 'msg': '角色不存在'}, 404
            parser = reqparse.RequestParser()
            parser.add_argument('name', type=str, required=True, help='请输入角色名称')
            parser.add_argument('desc', type=str)
            args = parser.parse_args()
            if args.get('name'):
                role.name = args.get('name')
            if args.get('desc') is not None:
                role.desc = args.get('desc')
            db.session.commit()
            return {'status': 200, 'msg': '修改角色成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '修改角色失败'}, 500


role_api.add_resource(Role, '/role/<int:id>/')


# 删除角色指定权限
class RoleMenu(Resource):
    @permission_required('/author_list')
    def delete(self, rid, mid):
        role = db.session.get(models.Role,rid)
        menu = db.session.get(models.Menu,mid)
        if all([role, menu]):
            if menu in role.menus:
                role.menus.remove(menu)
                if menu.level == 1:
                    for temp in menu.children:
                        if temp in role.menus:
                            role.menus.remove(temp)
                db.session.commit()
                return {'status': 200, 'msg': '删除角色菜单成功'}
            else:
                return {'status': 500, 'msg': '该角色没有此菜单'}
        else:
            return {'status': 500, 'msg': '角色或菜单不存在'}


role_api.add_resource(RoleMenu, '/role/<int:rid>/<int:mid>/')


# 分配权限
class SetMenu(Resource):
    @permission_required('/author_list')
    def post(self, rid):
        try:
            role = db.session.get(models.Role,rid)
            if not role:
                return {'status': 500, 'msg': '角色不存在'}
            data = request.get_json()
            mids = data.get('mids') if data else None
            role.menus = []
            if mids:
                mids = mids.split(',')
                for m in mids:
                    menu = db.session.get(models.Menu,int(m))
                    if menu:
                        role.menus.append(menu)
            db.session.commit()
            return {'status': 200, 'msg': '分配权限成功'}
        except Exception as e:
            db.session.rollback()
            return {'status': 500, 'msg': '分配权限失败'}


role_api.add_resource(SetMenu, '/role/<int:rid>/')