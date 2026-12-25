# 电商后台管理系统（练习项目）

前后端分离的电商后台，用于学习 Flask + Vue3 全栈开发。

## 技术栈

| 目录          | 技术栈                                              | 端口 |
| ------------- | --------------------------------------------------- | ---- |
| `flask-shop/` | Python / Flask / Flask-RESTful / SQLAlchemy / MySQL | 5000 |
| `vue-shop/`   | Vue3 / Element Plus / Axios / ECharts               | 8080 |

## 环境要求

- Python 3.10+
- Node.js 16+
- MySQL 8.0+

## 后端启动

### 1. 创建配置文件

在 `flask-shop/` 下新建 `.env`，内容如下（该文件不会提交到 git）：

```ini
MYSQL_USERNAME=root
MYSQL_PASSWORD=你的数据库密码
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_DB=flask_shop
SECRET_KEY=换成一串你自己的长随机字符
```

### 2. 安装依赖

```bash
cd flask-shop
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

### 3. 建数据库

在 MySQL 中执行：

```sql
CREATE DATABASE flask_shop DEFAULT CHARSET utf8mb4;
```

### 4. 建表

```bash
set FLASK_APP=manager.py       # cmd
# $env:FLASK_APP="manager.py"  # PowerShell
flask db upgrade
```

### 5. 初始化数据（按顺序执行）

```bash
python init_data.py        # 菜单 + 角色
python init_role_bind.py   # 账号绑定角色
python init_pwd.py         # 重置密码为 123456
python init_product.py     # 演示商品
```

### 6. 启动后端

```bash
python manager.py
```

运行在 http://127.0.0.1:5000

## 前端启动

```bash
cd vue-shop
npm install
npm run serve
```

运行在 http://localhost:8080

## 默认账号

| 账号    | 密码     | 角色       | 可见菜单           |
| ------- | -------- | ---------- | ------------------ |
| `admin` | `123456` | 超级管理员 | 全部               |
| `user1` | `123456` | 运营       | 商品管理、订单管理 |

## 主要功能

- **用户 / 角色 / 权限**：角色绑定菜单，侧边栏按角色动态渲染，接口级鉴权
- **商品**：三级分类、属性 SKU、图片上传、增删改查
- **订单**：列表搜索、详情弹窗（商品明细 + 物流时间线）、发货
- **数据统计**：客户消费占比、品类分布等 ECharts 图表
