from flask_restful import Resource, reqparse
from sqlalchemy import or_, func
from flask_shop import models, db
from flask_shop.order import order_api
from flask_shop.utils.permission import permission_required
from flask import request
from datetime import datetime



class Orders(Resource):
    @permission_required('/order_list')
    def get(self):
        '''取订单列表'''
        try:
            parser = reqparse.RequestParser()
            parser.add_argument('name', type=str, location='args')
            args = parser.parse_args()
            name = args.get('name')

            # 搜索：订单号（纯数字）、收货地址、下单用户的昵称，三个条件命中任意一个
            if name:
                filters = [
                    models.Order.address.like(f'%{name}%'),
                    models.Order.user.has(
                        models.User.nick_name.like(f'%{name}%')
                    ),
                ]
                if name.isdigit():
                    filters.append(models.Order.id == int(name))
                order_list = models.Order.query.filter(or_(*filters)).all()
            else:
                order_list = models.Order.query.all()

            return {
                'status': 200,
                'msg': '获取订单列表成功',
                'data': [order.to_dict() for order in order_list]
            }
        except Exception as e:
            print(e)
            return {'status': 500, 'msg': '获取订单列表失败'}


order_api.add_resource(Orders, '/orders/')


class Order(Resource):
    @permission_required('/order_list')
    def get(self, id):
        '''获取订单详情'''
        try:
            order = db.session.get(models.Order,id)
            if not order:
                return {'status': 500, 'msg': '订单不存在'}

            data = order.to_dict()
            # 把订单明细、快递也一起带上（前端详情页需要）
            data['order_detail'] = [d.to_dict() for d in order.order_detail]
            data['express'] = [e.to_dict() for e in order.express]

            return {
                'status': 200,
                'msg': '获取订单详情成功',
                'data': data
            }
        except Exception as e:
            print(e)
            return {'status': 500, 'msg': '获取订单详情失败'}
    @permission_required('/order_list')
    def put(self, id):
        '''修改订单状态：发货 / 标记已支付'''
        try:
            order = db.session.get(models.Order,id)
            if not order:
                return {'status': 404, 'msg': '订单不存在'}, 404

            data = request.get_json() or {}

            # ---- 发货 ----
            if 'is_send' in data:
                try:
                    is_send = int(data.get('is_send'))
                except (TypeError, ValueError):
                    return {'status': 400, 'msg': 'is_send 只能是 0 或 1'}

                if is_send not in (0, 1):
                    return {'status': 400, 'msg': 'is_send 只能是 0 或 1'}

                # 只有"从未发货变已发货"才补物流，避免重复点两次塞两条
                if is_send == 1 and order.is_send != 1:
                    db.session.add(models.Express(
                        oid=order.id,
                        content='商家已发货，包裹交由 顺丰速运 运输',
                        update_time=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    ))
                order.is_send = is_send

            # ---- 标记已支付 ----
            if 'pay_status' in data:
                try:
                    order.pay_status = int(data.get('pay_status'))
                except (TypeError, ValueError):
                    return {'status': 400, 'msg': 'pay_status 只能是 0 或 1'}

            db.session.commit()
            return {'status': 200, 'msg': '修改订单成功', 'data': order.to_dict()}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '修改订单失败'}


order_api.add_resource(Order, '/order/<int:id>/')


class Expresses(Resource):
    @permission_required('/order_list')
    def get(self, id):
        '''获取快递列表
        :param id: 订单id
        '''
        try:
            express_list = (
                models.Express.query
                .filter(models.Express.oid == id)
                .order_by(models.Express.update_time.desc())
                .all()
            )
            return {
                'status': 200,
                'msg': '获取快递列表成功',
                'data': [express.to_dict() for express in express_list]
            }
        except Exception as e:
            print(e)
            return {'status': 500, 'msg': '获取快递列表失败'}


order_api.add_resource(Expresses, '/expresses/<int:id>/')

class OrderUserGroup(Resource):
    '''各用户的订单消费金额，用于"客户消费占比"玫瑰图'''
    @permission_required(['/order_list', '/date_list'])
    def get(self):
        try:
            # 一条 SQL 搞定：按用户分组求和
            rows = (
                db.session.query(
                    models.User.nick_name,
                    func.sum(models.Order.price).label('total'),
                )
                .join(models.Order, models.Order.uid == models.User.id)
                .group_by(models.User.id)
                .order_by(func.sum(models.Order.price).desc())
                .all()
            )

            data = [
                {'name': row[0] or '游客', 'value': float(row[1] or 0)}
                for row in rows
            ]
            return {'status': 200, 'msg': '获取消费占比成功', 'data': data}
        except Exception as e:
            print(e)
            return {'status': 500, 'msg': '获取消费占比失败'}


order_api.add_resource(OrderUserGroup, '/order_group/')
