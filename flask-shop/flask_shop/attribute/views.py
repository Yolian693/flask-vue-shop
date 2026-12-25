from flask_restful import Resource, reqparse
from flask_shop import models, db
from flask_shop.attribute import attr_api
from flask_shop.utils.permission import permission_required


class Attributes(Resource):
    @permission_required(['/attribute_list', '/add_product'])
    def get(self):
        # 创建 RequestParser 对象
        parser = reqparse.RequestParser()
        # 添加参数（查询参数从 args 取）
        parser.add_argument('cid', type=int, required=True, location='args')
        parser.add_argument('_type', type=str, required=True, location='args')
        args = parser.parse_args()

        # 根据 cid 获取分类信息
        cate = db.session.get(models.Category,args.get('cid'))
        if not cate:
            return {'status': 500, 'msg': '分类不存在'}

        # 根据 _type 过滤属性
        attr_list = []
        if args.get('_type') == 'static':
            attr_list = [a.to_dict() for a in cate.attrs if a._type == 'static']
        elif args.get('_type') == 'dynamic':
            attr_list = [a.to_dict() for a in cate.attrs if a._type == 'dynamic']

        return {'status': 200, 'msg': '获取属性成功', 'data': attr_list}
    @permission_required('/attribute_list')
    def post(self):
        try:
            parser = reqparse.RequestParser()
            parser.add_argument('name', type=str, required=True)
            parser.add_argument('val', type=str)
            parser.add_argument('_type', type=str, required=True)
            parser.add_argument('cid', type=int, required=True)
            args = parser.parse_args()

            # 判断 val 是否传递
            if args.get('val'):
                c = models.Attribute(
                    name=args.get('name'),
                    val=args.get('val'),
                    _type=args.get('_type'),
                    cid=args.get('cid')
                )
            else:
                c = models.Attribute(
                    name=args.get('name'),
                    _type=args.get('_type'),
                    cid=args.get('cid')
                )

            db.session.add(c)
            db.session.commit()
            return {'status': 200, 'msg': '添加属性成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '添加属性失败'}

class Attribute(Resource):
    @permission_required('/attribute_list')
    def get(self, id):
        try:
            attr = db.session.get(models.Attribute,id)
            if not attr:
                return {'status': 500, 'msg': '属性不存在'}
            return {'status': 200, 'msg': '获取属性成功', 'data': attr.to_dict()}
        except Exception as e:
            print(e)
            return {'status': 500, 'msg': '获取属性失败'}
    @permission_required('/attribute_list')
    def put(self, id):
        try:
            attr = db.session.get(models.Attribute,id)
            if not attr:
                return {'status': 500, 'msg': '属性不存在'}

            parser = reqparse.RequestParser()
            parser.add_argument('name', type=str)
            parser.add_argument('val', type=str)
            parser.add_argument('_type', type=str)
            parser.add_argument('cid', type=int)
            args = parser.parse_args()

            if args.get('name'):
                attr.name = args.get('name')
            if args.get('val'):
                attr.val = args.get('val')
            if args.get('_type'):
                attr._type = args.get('_type')
            if args.get('cid'):
                attr.cid = args.get('cid')

            db.session.commit()
            return {'status': 200, 'msg': '修改属性成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '修改属性失败'}
    @permission_required('/attribute_list')
    def delete(self, id):
        try:
            attr = db.session.get(models.Attribute, id)     # 批次4改过的话就是这行
            if not attr:
                return {'status': 500, 'msg': '属性不存在'}

            # 已被商品使用的属性不许删，否则外键报错、前端只看到"删除失败"
            used = models.ProductAttribute.query.filter_by(attr_id=id).count()
            if used > 0:
                return {
                    'status': 400,
                    'msg': f'该属性已被 {used} 个商品使用，无法删除',
                }

            db.session.delete(attr)
            db.session.commit()
            return {'status': 200, 'msg': '删除属性成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '删除属性失败'}



attr_api.add_resource(Attributes, '/attributes/')
attr_api.add_resource(Attribute, '/attribute/<int:id>/')