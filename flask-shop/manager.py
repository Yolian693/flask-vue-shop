from flask_migrate import Migrate
from flask_cors import CORS
from flask_shop import create_app, db

app = create_app('development')
CORS(app, supports_credentials=True)        # 解决跨域问题
Migrate(app, db)


if __name__ == '__main__':
    app.run()

