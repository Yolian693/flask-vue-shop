import os
import uuid
import hashlib
from time import time
from flask import request, current_app
from flask_restful import Resource, reqparse
from flask_shop import models, db
from flask_shop.product import product_bp, product_api
from flask_shop.utils.permission import permission_required

def to_int(v, default=0):
    '''el-input 传来的是字符串，容错转 int'''
    try:
        return int(float(v))
    except (TypeError, ValueError):
        return default

# ---------- 商品列表 / 新增 ----------
class Products(Resource):
    @permission_required(['/product_list', '/add_product'])
    def get(self):
        try:
            parser = reqparse.RequestParser()
            parser.add_argument('name', type=str, location='args')
            args = parser.parse_args()
            name = args.get('name')

            if name:
                product_list = models.Product.query.filter(
                    models.Product.name.like(f'%{name}%')
                ).all()
            else:
                product_list = models.Product.query.all()

            return {
                'status': 200,
                'msg': '获取商品列表成功',
                'data': [product.to_dict() for product in product_list]
            }
        except Exception as e:
            print(e)
            return {'status': 500, 'msg': '获取商品列表失败'}
    @permission_required(['/product_list', '/add_product'])
    def post(self):
        def to_int(v):
            '''前端 el-input 传过来的是字符串，容错转 int'''
            try:
                return int(float(v))
            except (TypeError, ValueError):
                return 0

        try:
            data = request.get_json()
            if not data:
                return {'status': 400, 'msg': '请求参数错误'}

            name = (data.get('name') or '').strip()
            if not name:
                return {'status': 400, 'msg': '商品名称不能为空'}

            cid_three = data.get('cid_three')
            if not cid_three:
                return {'status': 400, 'msg': '请选择商品分类'}

            pics = data.get('pics') or []

            product = models.Product(
                name=name,
                price=float(data.get('price') or 0),
                number=to_int(data.get('number')),
                weight=to_int(data.get('weight')),
                introduce=data.get('introduce') or '',
                big_img=pics[0] if pics else '',
                small_img=pics[0] if pics else '',
                state=2,          # 演示项目：新增直接置"已通过"，省掉审核流程
                is_promote=0,
                hot_number=0,
                cid_one=data.get('cid_one'),
                cid_two=data.get('cid_two'),
                cid_three=cid_three,
            )
            db.session.add(product)
            db.session.flush()   # 关键：先拿到 product.id，但还没提交事务

            # 静态属性：一条一个值
            for a in data.get('attrs_static') or []:
                val = (a.get('checked') or '').strip() if isinstance(a.get('checked'), str) else a.get('checked')
                if val:
                    db.session.add(models.ProductAttribute(
                        product_id=product.id,
                        attr_id=a.get('id'),
                        val=str(val),
                    ))

            # 动态属性：勾选多个，逗号拼起来
            for a in data.get('attrs_dynamic') or []:
                checked = a.get('checked') or []
                if checked:
                    db.session.add(models.ProductAttribute(
                        product_id=product.id,
                        attr_id=a.get('id'),
                        val=','.join(checked),
                    ))

            db.session.commit()
            return {'status': 200, 'msg': '添加商品成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '添加商品失败'}


product_api.add_resource(Products, '/products/')


# ---------- 单个商品：删除 ----------
class Product(Resource):
    @permission_required('/product_list')
    def get(self, id):
        '''获取单个商品（编辑回显用）'''
        try:
            product = db.session.get(models.Product,id)
            if not product:
                return {'status': 500, 'msg': '商品不存在'}

            data = product.to_dict()
            # 附带属性值，方便以后做"编辑属性"时回显
            data['attrs'] = [
                {'attr_id': a.attr_id, 'val': a.val}
                for a in product.attrs
            ]
            return {'status': 200, 'msg': '获取商品成功', 'data': data}
        except Exception as e:
            print(e)
            return {'status': 500, 'msg': '获取商品失败'}
    @permission_required('/product_list')
    def put(self, id):
        '''修改商品基础信息（名称/价格/库存/权重/状态）'''
        try:
            product = db.session.get(models.Product,id)
            if not product:
                return {'status': 500, 'msg': '商品不存在'}

            data = request.get_json() or {}

            name = (data.get('name') or '').strip()
            if not name:
                return {'status': 400, 'msg': '商品名称不能为空'}
            product.name = name

            # 数字字段：传了才改，空字符串视为"不改"
            if data.get('price') not in (None, ''):
                product.price = float(data.get('price'))
            if data.get('number') not in (None, ''):
                product.number = to_int(data.get('number'))
            if data.get('weight') not in (None, ''):
                product.weight = to_int(data.get('weight'))
            if data.get('state') not in (None, ''):
                product.state = to_int(data.get('state'))

            db.session.commit()
            return {'status': 200, 'msg': '修改商品成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '修改商品失败'}
    @permission_required('/product_list')
    def delete(self, id):
        '''删除商品'''
        try:
            product = db.session.get(models.Product,id)
            if not product:
                return {'status': 500, 'msg': '商品不存在'}

            db.session.delete(product)
            db.session.commit()
            return {'status': 200, 'msg': '删除商品成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '删除商品失败'}


product_api.add_resource(Product, '/product/<int:id>/')


# ---------- 图片上传 ----------
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}


def allowed_img(filename):
    return (
        '.' in filename
        and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS
    )


@product_bp.route('/upload_img/', methods=['POST'])
@permission_required('/add_product')
def upload_img():
    img_file = request.files.get('file')
    if not img_file:
        return {'status': 500, 'msg': '图片不存在'}

    if not allowed_img(img_file.filename):
        return {'status': 500, 'msg': '图片类型不允许上传'}

    try:
        suffix = img_file.filename.rsplit('.', 1)[1].lower()
        new_name = f"{uuid.uuid4().hex}.{suffix}"

        upload_dir = current_app.config.get('UPLOAD_FOLDER') or os.path.join(
            current_app.root_path, 'static', 'uploads'
        )
        os.makedirs(upload_dir, exist_ok=True)

        save_path = os.path.join(upload_dir, new_name)
        img_file.save(save_path)
        return {
            'status': 200,
            'msg': '上传成功',
            'data': {
                'filename': new_name,
                'url': f'/static/upload/{new_name}',
                'path': f'/static/upload/{new_name}'
            }
        }
    except Exception as e:
        print(e)
        return {'status': 500, 'msg': '图片上传失败'}


def md5_file():
    md5 = hashlib.md5()
    timestamp = str(time())
    md5.update(timestamp.encode())
    return md5.hexdigest()