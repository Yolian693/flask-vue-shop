"""
只恢复「用户 - 角色」的绑定关系，不动角色本身，也不动菜单。

为什么单独做一个脚本：
    init_data.py 会清空并重建菜单和角色，动静太大；
    日常最常见的问题只是"某个账号的角色丢了"，用这个脚本 1 秒修好。

用法（在 flask-shop 目录、激活 venv 后）：
    python init_role_bind.py                # admin -> 超级管理员(1)，其他账号 -> 运营(2)
    python init_role_bind.py --all-admin    # 所有账号都绑超级管理员（演示最省事）
"""

import sys

from flask_shop import create_app, db, models

app = create_app('development')

ADMIN_ROLE_ID = 1       # 超级管理员
STAFF_ROLE_ID = 2       # 运营
ADMIN_NAMES = {'admin'}  # 哪些账号名算管理员


def main():
    all_admin = '--all-admin' in sys.argv

    with app.app_context():
        # ① 角色必须存在，否则先跑 init_data.py
        role_ids = {r.id for r in models.Role.query.all()}
        if not role_ids:
            print('角色表是空的，请先执行：python init_data.py')
            return

        # ② 逐个账号纠正绑定
        changed = 0
        for u in models.User.query.order_by(models.User.id).all():
            if all_admin:
                target = ADMIN_ROLE_ID
            else:
                target = ADMIN_ROLE_ID if u.name in ADMIN_NAMES else STAFF_ROLE_ID

            if target not in role_ids:
                print(f'跳过 {u.name}：角色 {target} 不存在')
                continue

            if u.role_id != target:
                print(f'{u.name}: 角色 {u.role_id} -> {target}')
                u.role_id = target
                changed += 1

        db.session.commit()

        # ③ 打印最终结果，方便肉眼核对
        print('\n当前绑定：')
        for u in models.User.query.order_by(models.User.id).all():
            print(f'  {u.name:<8} 角色：{u.role.name if u.role else "无"}')
        print(f'\n共更新 {changed} 个账号')


if __name__ == '__main__':
    main()
