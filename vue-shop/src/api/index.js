// 引入封装好的 axios
import axios from "../utils/request.js";
// 引入接口列表
import base from "./base.js";

const api = {
  // ---------- 认证 / 用户 ----------
  login(params) {
    return axios.post(base.baseUrl + base.login, params);
  },
  test_response(params) {
    return axios.get(base.baseUrl + base.test_response, { params });
  },
  get_user_list(params) {
    return axios.get(base.baseUrl + base.get_users, { params });
  },
  add_user(params) {
    // 注意：直接传 params，不要再包一层 { params }
    return axios.post(base.baseUrl + base.get_users, params);
  },
  get_user_by_id(id) {
    return axios.get(base.baseUrl + base.get_user_by_id + id + "/");
  },
  edit_user(id, params) {
    return axios.put(base.baseUrl + base.edit_user + id + "/", params);
  },
  delete_user(id) {
    return axios.delete(base.baseUrl + base.delete_user + id + "/");
  },
  reset_user_password(id) {
    // 后端只接受 PUT，用 GET 会 405
    return axios.put(base.baseUrl + base.rest_user_password + id + "/");
  },

  // ---------- 菜单 / 角色 ----------
  get_menu(params) {
    return axios.get(base.baseUrl + base.get_menu, { params });
  },
  get_menu_list(params) {
    return axios.get(base.baseUrl + base.get_menu_list, { params });
  },
  get_user_menus() {
    return axios.get(base.baseUrl + base.get_user_menus);
  },
  get_role_list(params) {
    return axios.get(base.baseUrl + base.get_author_list, { params });
  },
  del_role_menu(rid, mid) {
    return axios.delete(
      base.baseUrl + base.del_role_menu + rid + "/" + mid + "/",
    );
  },
  set_menu(rid, mids) {
    // mids 统一传 "1,2,3" 这种逗号字符串
    return axios.post(base.baseUrl + base.set_menu + rid + "/", { mids });
  },
  add_role(params) {
    return axios.post(base.baseUrl + base.get_author_list, params);
  },
  edit_role(id, params) {
    return axios.put(base.baseUrl + base.role + id + "/", params);
  },
  del_role(id) {
    return axios.delete(base.baseUrl + base.role + id + "/");
  },

  // ---------- 分类 ----------
  get_category(level) {
    return axios.get(base.baseUrl + base.get_category, { params: { level } });
  },
  add_category(params) {
    return axios.post(base.baseUrl + base.add_category, params);
  },

  // ---------- 属性 ----------
  get_attr_by_category(cid, _type) {
    return axios.get(base.baseUrl + base.get_attr_by_category, {
      params: { cid, _type },
    });
  },
  add_attribute(params) {
    return axios.post(base.baseUrl + base.add_attr, params);
  },
  add_attr_value(id, params) {
    return axios.put(base.baseUrl + base.add_attr_value + id + "/", params);
  },
  update_attr_value(id, params) {
    return axios.put(base.baseUrl + base.update_attr_value + id + "/", params);
  },
  del_attribute(id) {
    return axios.delete(base.baseUrl + base.update_attr_value + id + "/");
  },
  // ---------- 商品 ----------
  get_product_list(name) {
    return axios.get(base.baseUrl + base.get_product_list, {
      params: name ? { name } : {},
    });
  },
  delete_product(id) {
    return axios.delete(base.baseUrl + base.delete_product + id + "/");
  },
  add_product(params) {
    return axios.post(base.baseUrl + base.add_product, params);
  },
  get_product_by_id(id) {
    return axios.get(base.baseUrl + base.product + id + "/");
  },
  update_product(id, params) {
    return axios.put(base.baseUrl + base.product + id + "/", params);
  },
  // ---------- 订单 / 统计 ----------
  get_order_list(params) {
    return axios.get(base.baseUrl + base.get_orders, { params });
  },
  get_express(id) {
    return axios.get(base.baseUrl + base.get_express + id + "/");
  },
  get_order(id) {
    return axios.get(base.baseUrl + base.get_order + id + "/");
  },
  update_order(id, data) {
    return axios.put(base.baseUrl + base.get_order + id + "/", data);
  },
  get_category_group() {
    return axios.get(base.baseUrl + base.get_cate_group);
  },
  get_order_group() {
    return axios.get(base.baseUrl + base.get_order_group);
  },
};

export default api;
