from flask_restful import Resource, reqparse
from flask import request, current_app
from flask_shop import models, db
from flask_shop.category import cate_api, cate_bp
from sqlalchemy import func,text
from flask_shop.utils.permission import permission_required



class Categorys(Resource):
    # 分类树是共用接口：分组管理、属性列表、添加商品都要调
    @permission_required(['/group_list', '/attribute_list', '/add_product'])
    def get(self):
        # 获取查询参数 level，不传默认 3
        level = request.args.get('level')
        pnum = request.args.get('pnum')
        psize = request.args.get('psize')
        try:
            level = int(level)
        except (TypeError, ValueError):
            level = 3
        # 获取所有的分类信息query对象
        base_query = models.Category.query.filter(models.Category.level == 1)
        # 判断是否传递了分页参数
        if all([pnum,psize]):
            # 获取所有一级分类（Pagination 对象要取 .items 才是列表）
            page_obj = base_query.paginate(page=int(pnum), per_page=int(psize), error_out=False)
            cates = page_obj.items
        else:
            # 查询所有的分类信息
            cates = base_query.all()
        # 组装树
        cate_list = self.to_tree(cates, level)
        return {'status': 200, 'msg': '获取分类成功', 'data': cate_list}

    def to_tree(self, info: list, level):
        # 定义一个空列表，用于存储当前层的分类信息
        info_list = []
        # 遍历当前层的分类
        for i in info:
            i_dict = i.to_dict()
            # 当前层级小于目标层级，才继续往下查子分类
            if i.level < level:
                i_dict['children'] = self.to_tree(i.children, level)
            info_list.append(i_dict)
        return info_list
    @permission_required('/group_list')     # ← 只有分组管理能加分类
    def post(self):
        try:
            # 创建 RequestParser 对象
            parser = reqparse.RequestParser()
            # 添加参数
            parser.add_argument('name', type=str, required=True, help='请输入分类名称')
            parser.add_argument('level', type=int, required=True, help='请输入分类级别')
            parser.add_argument('pid', type=int)
            # 解析参数
            args = parser.parse_args()

            # 判断是否传了 pid（一级分类不传 pid 或为 None）
            if args.get('pid'):
                c = models.Category(
                    name=args.get('name'),
                    level=args.get('level'),
                    pid=args.get('pid')
                )
            else:
                c = models.Category(
                    name=args.get('name'),
                    level=args.get('level')
                )

            # 保存到数据库
            db.session.add(c)
            db.session.commit()
            return {'status': 200, 'msg': '添加分类成功'}
        except Exception as e:
            db.session.rollback()
            print(e)
            return {'status': 500, 'msg': '添加分类失败'}

cate_api.add_resource(Categorys, '/categorys/')

# 按分类等级分组统计数量的接口函数 cate_grup
@cate_bp.route('/cate_grup/')
@permission_required(['/group_list', '/date_list'])   # ← 图表页也用
def cate_grup():
    '''根据 level 获取分类分组信息'''
    try:
        # 用原生 SQL 按 level 分组计数
        sql = 'SELECT level, COUNT(1) FROM t_category GROUP BY level'
        rs = db.session.execute(text(sql)).all()
        # rs 类似 [(1, 5), (2, 20), (3, 60)]

        # 组装成图表需要的数据
        data = {
            'name': '分类数量',
            'xAxis': [f'{r[0]}级分类' for r in rs],
            'series': [r[1] for r in rs]
        }
        return {'status': 200, 'msg': '获取数据成功', 'data': data}
    except Exception as e:
        print(e)
        return {'status': 500, 'msg': '获取数据失败'}