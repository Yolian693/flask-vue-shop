/**
 * 存放所有网络请求地址
 */
const base = {
  baseUrl: "http://localhost:5000", // 服务器地址
  login: "/user/login/", // 登录地址
  //测试response的拦截器是否好用
  test_response: "/user/test/",
  //获取菜单,以树形结构返回
  get_menu: "/menu/menus/?type_=tree",
  //获取菜单,以列表结构返回
  get_menu_list: "/menu/menus/",
  // 当前登录用户有权限的菜单树
  get_user_menus: "/menu/user_menus/",
  //获取用户列表
  get_users: "/user/users/",
  //根据id获取用户信息
  get_user_by_id: "/user/user/",
  //编辑用户信息
  edit_user: "/user/user/",
  //删除用户
  delete_user: "/user/user/",
  //重置用户密码
  rest_user_password: "/user/reset_pwd/",
  //获取角色列表
  get_author_list: "/roles/",
  //删除角色菜单
  del_role_menu: "/role/",
  // 单个角色：修改 / 删除共用同一地址
  role: "/role/",
  //设置角色菜单
  set_menu: "/role/",
  //获取分类列表
  get_category: "/categorys/",
  //添加分类
  add_category: "/categorys/",
  //根据分类获取属性
  get_attr_by_category: "/attributes/",
  //添加属性
  add_attr: "/attributes/",
  //添加属性值
  add_attr_value: "/attribute/",
  //更新属性值
  update_attr_value: "/attribute/",
  //获取商品列表
  get_product_list: "/products/",
  //删除商品
  delete_product: "/product/",
  // 单个商品：查详情 / 修改 / 删除 共用同一地址
  product: "/product/",
  //上传图片
  upload_img: "/upload_img/",
  //添加商品
  add_product: "/products/",
  //获取订单列表
  get_orders: "/orders/",
  //获取订单详情（含商品明细 + 物流）
  get_order: "/order/",
  //获取物流信息
  get_express: "/expresses/",
  //获取分类组
  get_cate_group: "/cate_grup/",
  // 获取各用户消费占比
  get_order_group: "/order_group/",
};

export default base;
