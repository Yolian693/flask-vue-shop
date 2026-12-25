"""
商品演示数据 备份 / 恢复 脚本

为什么需要它：
    后台没有"新增商品"以外的商品维护接口，一旦误删演示商品，
    只能手工往数据库插数据。这个脚本把商品（含属性值）导出成 JSON，
    随时可以一键还原。

用法（在 flask-shop 目录下、激活 venv 后执行）：
    python init_product.py dump      # 导出当前商品到 products_backup.json
    python init_product.py restore   # 按 JSON 还原（缺的新增，有的更新，不会删你没有的商品）

特点：
    - 保留商品原始 id（订单明细 t_order_detail.pid 可能引用它）
    - 不做全表删除，避免撞外键，也避免误删你后来自己加的商品
    - 可重复执行
"""

import json
import os
import sys

from flask_shop import create_app, db, models

# 需要备份/还原的商品字段
FIELDS = [
    'name', 'price', 'number', 'introduce',
    'big_img', 'small_img', 'state', 'is_promote',
    'hot_number', 'weight',
    'cid_one', 'cid_two', 'cid_three',
]

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
BACKUP_FILE = os.path.join(BASE_DIR, 'products_backup.json')

app = create_app('development')


def dump():
    """把当前所有商品 + 属性值导出成 JSON"""
    with app.app_context():
        products = models.Product.query.order_by(models.Product.id).all()

        payload = []
        for p in products:
            item = {'id': p.id}
            for f in FIELDS:
                item[f] = getattr(p, f)
            # 属性值：只存 attr_id 和 val，恢复时按商品重新挂
            item['attrs'] = [
                {'attr_id': a.attr_id, 'val': a.val}
                for a in models.ProductAttribute.query.filter_by(product_id=p.id).all()
            ]
            payload.append(item)

        data = {'count': len(payload), 'products': payload}

        with open(BACKUP_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f'已导出 {len(payload)} 个商品 -> {BACKUP_FILE}')


def restore():
    """按 JSON 还原：缺的补、有的改。不会删除数据库里多出来的商品"""
    if not os.path.exists(BACKUP_FILE):
        print(f'找不到备份文件：{BACKUP_FILE}')
        print('请先执行：python init_product.py dump')
        return

    with open(BACKUP_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    added = updated = 0

    with app.app_context():
        for item in data.get('products', []):
            p = db.session.get(models.Product, item['id'])
            if p is None:
                p = models.Product(id=item['id'])
                db.session.add(p)
                added += 1
            else:
                updated += 1

            for field in FIELDS:
                if field in item:
                    setattr(p, field, item[field])

            # 属性值：先清掉这个商品原有属性，再按备份重建
            models.ProductAttribute.query.filter_by(product_id=p.id).delete()
            for a in item.get('attrs', []):
                db.session.add(models.ProductAttribute(
                    product_id=p.id,
                    attr_id=a.get('attr_id'),
                    val=a.get('val'),
                ))

        db.session.commit()
        total = models.Product.query.count()
        print(f'还原完成：新增 {added} 个，更新 {updated} 个，当前商品总数 {total}')


if __name__ == '__main__':
    action = sys.argv[1] if len(sys.argv) > 1 else 'dump'

    if action == 'dump':
        dump()
    elif action == 'restore':
        restore()
    else:
        print('用法：')
        print('    python init_product.py dump      # 备份')
        print('    python init_product.py restore   # 还原')
