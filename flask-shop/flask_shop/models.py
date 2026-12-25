from datetime import datetime
from flask_shop import db
from werkzeug.security import generate_password_hash, check_password_hash


class BaseModel(object):
    create_time = db.Column(db.DateTime, default=datetime.now)
    update_time = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)


class User(db.Model, BaseModel):
    __tablename__ = 't_users'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(32), unique=True, nullable=False)
    pwd = db.Column(db.String(255))
    nick_name = db.Column(db.String(32))
    phone = db.Column(db.String(11))
    email = db.Column(db.String(32))

    # 用户与角色：多对一
    role_id = db.Column(db.Integer, db.ForeignKey('t_roles.id'))

    @property
    def password(self):
        return self.pwd

    @password.setter
    def password(self, pwd):
        # 密码加密
        self.pwd = generate_password_hash(pwd)

    def check_password(self, pwd):
        # 校验密码
        return check_password_hash(self.pwd, pwd)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'nick_name': self.nick_name,
            'phone': self.phone,
            'email': self.email,
            'role_name': self.role.name if self.role else '',
            'role_id': self.role.id if self.role else '',
        }


# 角色-菜单 多对多中间表
trm = db.Table(
    't_roles_menus',
    db.Column('role_id', db.Integer, db.ForeignKey('t_roles.id')),
    db.Column('menu_id', db.Integer, db.ForeignKey('t_menus.id')),
)


class Menu(db.Model, BaseModel):
    __tablename__ = 't_menus'          # 修正：与 ForeignKey 指向的 t_menus 一致
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(32), unique=True, nullable=False)
    level = db.Column(db.Integer, default=1)
    path = db.Column(db.String(32))
    pid = db.Column(db.Integer, db.ForeignKey('t_menus.id'))   # 修正：ForeignKey 大写 K
    children = db.relationship('Menu', backref=db.backref('parent', remote_side=[id]))
    roles = db.relationship('Role', secondary=trm, backref='menus')

    def to_dict_tree(self):
        return {
            'id': self.id,
            'name': self.name,
            'level': self.level,
            'path': self.path,
            'pid': self.pid,
            'children': [child.to_dict_tree() for child in self.children],
        }

    def to_dict_list(self):
        return {
            'id': self.id,
            'name': self.name,
            'path': self.path,
            'level': self.level,
            'pid': self.pid,
        }


class Role(db.Model):
    __tablename__ = 't_roles'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(32), unique=True, nullable=False)
    desc = db.Column(db.String(128))

    # 角色与用户：一对多，backref='role' 让 user.role 拿到角色
    users = db.relationship('User', backref='role')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'desc': self.desc,
            'user_count': len(self.users),   # ← 新增：该角色下的账号数
            'menus': self.get_menu_dict(),
        }

    def get_menu_dict(self):
        menu_list = []
        # 按 id 排序，保证顺序稳定（下面用 sorted 结果遍历）
        menus = sorted(self.menus, key=lambda temp: temp.id)
        for m in menus:
            if m.level == 1:
                first_dict = m.to_dict_list()
                first_dict['children'] = []
                for m2 in menus:
                    if m2.level == 2 and m2.pid == m.id:
                        first_dict['children'].append(m2.to_dict_list())
                menu_list.append(first_dict)
        return menu_list


class Category(db.Model):
    __tablename__ = 't_category'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(32), nullable=False)
    level = db.Column(db.Integer, default=1)
    pid = db.Column(db.Integer, db.ForeignKey('t_category.id'))

    children = db.relationship(
        'Category',
        backref=db.backref('parent', remote_side=[id])
    )

    # 一个分类下可以有多个属性（attribute/views.py 里用的 cate.attrs 就靠这行）
    attrs = db.relationship('Attribute', backref='category')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'level': self.level,
            'pid': self.pid,
        }


class Attribute(db.Model):
    '''商品属性表：静态属性（如品牌/材质）与动态属性（如颜色/尺码）'''
    __tablename__ = 't_attribute'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(32), nullable=False)      # 属性名：颜色、尺码、品牌
    val = db.Column(db.String(255))                       # 属性值，多个用英文逗号分隔：红,蓝,黑
    _type = db.Column(db.String(16), default='static')    # static 静态 / dynamic 动态
    cid = db.Column(db.Integer, db.ForeignKey('t_category.id'))

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            # 注意：这里必须返回数组。前端 AttributeView 直接用 v-for 遍历 val，
            # 还调用了 val.push() 和 val.join(',')，字符串会挂
            'val': self.val.split(',') if self.val else [],
            '_type': self._type,
            'cid': self.cid,
        }

class ProductAttribute(db.Model):
    '''商品-属性 关联表：记录某商品某属性的具体值'''
    __tablename__ = 't_product_attribute'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    product_id = db.Column(db.Integer, db.ForeignKey('t_product.id'))
    attr_id = db.Column(db.Integer, db.ForeignKey('t_attribute.id'))
    val = db.Column(db.String(255))   # 静态：单个值；动态：逗号分隔的多个值

    def to_dict(self):
        return {
            'id': self.id,
            'product_id': self.product_id,
            'attr_id': self.attr_id,
            'val': self.val,
        }

class Product(db.Model):
    __tablename__ = 't_product'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(512), nullable=False)
    price = db.Column(db.Float, default=0)
    number = db.Column(db.Integer, default=0)
    introduce = db.Column(db.Text)                    # 商品介绍
    big_img = db.Column(db.String(255))               # 商品大图
    small_img = db.Column(db.String(255))             # 商品小图
    state = db.Column(db.Integer)                     # 0未通过 1审核中 2已通过
    is_promote = db.Column(db.Integer)                # 是否促销
    hot_number = db.Column(db.Integer)                # 热度
    weight = db.Column(db.Integer)                    # 权重

    cid_one = db.Column(db.Integer, db.ForeignKey('t_category.id'))
    cid_two = db.Column(db.Integer, db.ForeignKey('t_category.id'))
    cid_three = db.Column(db.Integer, db.ForeignKey('t_category.id'))

    # 商品与三级分类的关联（多对一）
    category = db.relationship('Category', foreign_keys=[cid_three])
    # 商品的属性值：删商品时一起删（cascade）
    attrs = db.relationship(
        'ProductAttribute',
        backref='product',
        cascade='all, delete-orphan',
    )

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'price': self.price,
            'number': self.number,
            'introduce': self.introduce,
            'big_img': self.big_img,
            'small_img': self.small_img,
            'state': self.state,
            'is_promote': self.is_promote,
            'hot_number': self.hot_number,
            'weight': self.weight,
            'cid_one': self.cid_one,
            'cid_two': self.cid_two,
            'cid_three': self.cid_three,
            'category': self.category.name if self.category else '',
        }


class Order(db.Model, BaseModel):
    __tablename__ = 't_order'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    price = db.Column(db.Float, default=0)
    number = db.Column(db.Integer, default=0)
    pay_status = db.Column(db.Integer, default=0)   # 0 未支付 1 已支付
    is_send = db.Column(db.Integer, default=0)      # 0 未发货 1 已发货
    fapiao_title = db.Column(db.String(255))
    fapiao_content = db.Column(db.String(255))
    address = db.Column(db.String(255))
    uid = db.Column(db.Integer, db.ForeignKey('t_users.id'))

    # 订单属于一个用户（多对一），通过 uid 外键关联 User
    user = db.relationship('User', foreign_keys=[uid], backref='orders')
    order_detail = db.relationship('OrderDetail', backref='order')
    express = db.relationship('Express', backref='order')

    def to_dict(self):
        return {
            'id': self.id,
            'price': self.price,
            'number': self.number,
            'pay_status': self.pay_status,
            'is_send': self.is_send,
            'fapiao_title': self.fapiao_title,
            'fapiao_content': self.fapiao_content,
            'address': self.address,
            'uid': self.uid,
            'user': self.user.nick_name if self.user else '',
        }


class OrderDetail(db.Model):
    '''订单详情表'''
    __tablename__ = 't_order_detail'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    oid = db.Column(db.Integer, db.ForeignKey('t_order.id'))
    pid = db.Column(db.Integer, db.ForeignKey('t_product.id'))
    number = db.Column(db.Integer, default=0)
    price = db.Column(db.Float, default=0)
    total_price = db.Column(db.Float, default=0)
    # 通过 pid 关联商品，用来取名称和图片
    product = db.relationship('Product', foreign_keys=[pid])

    def to_dict(self):
        return {
            'id': self.id,
            'oid': self.oid,
            'pid': self.pid,
            'number': self.number,
            'price': self.price,
            'total_price': self.total_price,
            'pname': self.product.name if self.product else '',
            'pic': self.product.small_img if self.product else '',
        }


class Express(db.Model):
    '''快递表'''
    __tablename__ = 't_express'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    oid = db.Column(db.Integer, db.ForeignKey('t_order.id'))
    content = db.Column(db.String(256))
    update_time = db.Column(db.String(256))

    def to_dict(self):
        return {
            'id': self.id,
            'oid': self.oid,
            'content': self.content,
            'update_time': self.update_time,
        }