from flask_shop import create_app, db, models
from flask_shop.models import trm

app = create_app('development')

# 一级菜单：id 固定 1~5，前端侧边栏图标按 id 取，不能乱
LEVEL1 = [
    (1, '用户管理'),
    (2, '权限管理'),
    (3, '商品管理'),
    (4, '订单管理'),
    (5, '数据统计'),
]

# 二级菜单：(名称, 路由路径, 父级id)
LEVEL2 = [
    ('用户列表', '/user_list', 1),
    ('角色列表', '/author_list', 2),
    ('权限列表', '/role_list', 2),
    ('分类列表', '/group_list', 3),
    ('属性列表', '/attribute_list', 3),
    ('商品列表', '/product_list', 3),
    ('添加商品', '/add_product', 3),
    ('订单列表', '/order_list', 4),
    ('数据图表', '/date_list', 5),
]

ROLES = [
    (1, '超级管理员', '拥有全部菜单权限'),
    (2, '运营', '只有商品和订单权限'),
]

with app.app_context():
    # ① 先解除用户与角色的绑定，否则删角色会撞外键
    for u in models.User.query.all():
        u.role_id = None
    db.session.commit()

    # ② 清空旧数据（先子后父，Menu 的 pid 是自关联外键）
    db.session.execute(trm.delete())
    models.Menu.query.filter_by(level=2).delete()
    models.Menu.query.filter_by(level=1).delete()
    models.Role.query.delete()
    db.session.commit()

    # ③ 一级菜单
    for mid, name in LEVEL1:
        db.session.add(models.Menu(id=mid, name=name, level=1, path='/'))

    # ④ 二级菜单，id 用 101 起，跟一级的 1~5 明确分开
    for i, (name, path, pid) in enumerate(LEVEL2, start=101):
        db.session.add(models.Menu(id=i, name=name, level=2, path=path, pid=pid))
    db.session.commit()

    # ⑤ 角色
    for rid, name, desc in ROLES:
        db.session.add(models.Role(id=rid, name=name, desc=desc))
    db.session.commit()

    admin_role = db.session.get(models.Role,1)
    ops_role = db.session.get(models.Role,2)

    # 超级管理员：全部菜单（一级和二级都必须给，前端靠一级的 children 展示）
    admin_role.menus = models.Menu.query.all()

    # 运营：只要商品管理 + 订单管理（连同它们的子菜单）
    ops_menus = []
    for m in models.Menu.query.filter_by(level=1).all():
        if m.name in ('商品管理', '订单管理'):
            ops_menus.append(m)
            ops_menus.extend(m.children)
    ops_role.menus = ops_menus

    # ⑥ admin 绑到超级管理员
    admin_user = models.User.query.filter_by(name='admin').first()
    admin_user.role_id = 1
    db.session.commit()

    print('一级菜单:', models.Menu.query.filter_by(level=1).count())
    print('二级菜单:', models.Menu.query.filter_by(level=2).count())
    print('角色数量:', models.Role.query.count())
    print('admin 的角色:', admin_user.role.name if admin_user.role else '无')
