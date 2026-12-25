import axios from "axios";
import { ElMessage } from "element-plus";

const errorHandle = (status, info) => {
  switch (status) {
    case 400:
      console.log("语义错误");
      break;
    case 401:
      console.log("服务器认证失败");
      break;
    case 403:
      ElMessage.warning((info && info.msg) || "你没有访问该功能的权限");
      break;
    case 404:
      console.log("请检查网络请求地址");
      break;
    case 500:
      console.log("服务器发生意外");
      break;
    case 502:
      console.log("服务器无响应");
      break;
    default:
      console.log(info);
      break;
  }
};

const instance = axios.create({
  timeout: 5000,
});

// ---------- 请求拦截：带上 token ----------
instance.interceptors.request.use(
  (config) => {
    const token = sessionStorage.getItem("token");
    if (token) {
      config.headers.token = token;
    }
    return config;
  },
  (error) => Promise.reject(error),
);

// ---------- 未登录统一处理 ----------
// 注意：这里绝对不要 import router。
// request.js → router → LoginView → api → request.js 会形成循环依赖，
// 结果是 axios 变成 undefined，报 "Cannot read properties of undefined (reading 'post')"
const redirectToLogin = () => {
  sessionStorage.removeItem("token");
  if (!window.location.pathname.startsWith("/login")) {
    window.location.href = "/login";
  }
};

// ---------- 响应拦截 ----------
instance.interceptors.response.use(
  (response) => {
    // 后端把业务状态放在 response.data.status 里
    if (response.data && response.data.status === 401) {
      redirectToLogin();
      return Promise.reject(response);
    }
    return Promise.resolve(response);
  },
  (error) => {
    const { response } = error;
    if (response) {
      if (response.status === 401) {
        redirectToLogin();
      }
      errorHandle(response.status, response.data);
      if (response.data && response.data.status === 403) {
        ElMessage.warning(response.data.msg || "你没有访问该功能的权限");
        return Promise.reject(response);
      }
    } else {
      console.log("网络请求中断");
    }
    // 必须抛出去，否则调用方的 .catch 永远不触发
    return Promise.reject(error);
  },
);

export default instance;
