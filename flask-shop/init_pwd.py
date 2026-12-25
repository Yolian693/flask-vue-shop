"""
重置用户密码（开发环境专用）

用法：
    python init_pwd.py                    # 全部账号重置为 123456
    python init_pwd.py user1              # 只重置 user1，密码 123456
    python init_pwd.py user1 888888       # 只重置 user1，密码 888888

注意：
    - 必须走 user.password = 'xxx' 的 setter，它内部会 generate_password_hash
    - 直接改 user.pwd = '123456' 存进去还是明文，登录照样失败
"""

import sys

from flask_shop import create_app, db, models

app = create_app('development')

DEFAULT_PWD = '123456'

target = sys.argv[1] if len(sys.argv) > 1 else 'all'
new_pwd = sys.argv[2] if len(sys.argv) > 2 else DEFAULT_PWD


with app.app_context():
    if target == 'all':
        users = models.User.query.order_by(models.User.id).all()
    else:
        user = models.User.query.filter_by(name=target).first()
        if not user:
            print(f'账号 {target} 不存在')
            sys.exit(1)
        users = [user]

    if not users:
        print('没有任何账号')
        sys.exit(1)

    for user in users:
        user.password = new_pwd      # ← setter 内生成哈希

    db.session.commit()

    print(f'已重置 {len(users)} 个账号的密码为：{new_pwd}\n')
    for user in users:
        # 哈希长度 162 才是真的写进去了
        print(f'  {user.name:<8} pwd 长度 {len(user.pwd)}')

