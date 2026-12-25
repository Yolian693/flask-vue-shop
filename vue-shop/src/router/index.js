import { createRouter, createWebHistory } from "vue-router";
import LoginView from "../views/LoginView.vue";
import HomeView from "../views/HomeView.vue";
import { ElMessage } from "element-plus";

const routes = [
  {
    path: "/",
    name: "home",
    component: HomeView,
    redirect: { name: "welcome" },
    children: [
      {
        path: "/welcome",
        name: "welcome",
        component: () => import("../views/WelcomeView.vue"),
      },
      {
        path: "/user_list",
        name: "user_list",
        component: () => import("../views/UserView.vue"),
      },
      {
        path: "/role_list",
        name: "role_list",
        component: () => import("../views/MenuView.vue"),
      },
      {
        path: "/author_list",
        name: "author_list",
        component: () => import("../views/AuthorView.vue"),
      },
      {
        path: "/group_list",
        name: "group_list",
        component: () => import("../views/GroupView.vue"),
      },
      {
        path: "/attribute_list",
        name: "attribute_list",
        component: () => import("../views/AttributeView.vue"),
      },
      {
        path: "/product_list",
        name: "product_list",
        component: () => import("../views/ProductView.vue"),
      },
      {
        path: "/add_product",
        name: "add_product",
        component: () => import("../views/AddProductView.vue"),
      },
      {
        path: "/order_list",
        name: "order_list",
        component: () => import("../views/OrderView.vue"),
      },
      {
        path: "/date_list",
        name: "date_list",
        component: () => import("../views/DateView.vue"),
      },
    ],
  },
  {
    path: "/login",
    name: "login",
    component: LoginView,
  },
  {
    path: "/:pathMatch(.*)*",
    name: "NotFound",
    component: () => import("../views/NotFoundView.vue"),
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;

// 做router跳转的login_required验证
router.beforeEach((to, from, next) => {
  // 登录页：直接放行
  if (to.path === "/login") {
    return next();
  }

  // 没 token：踢回登录页
  const token = sessionStorage.getItem("token");
  if (!token) {
    return next("/login");
  }

  // 白名单：首页和欢迎页永远可进（否则运营账号一登录就被自己拦住）
  const whiteList = ["/", "/welcome"];
  if (whiteList.includes(to.path)) {
    return next();
  }

  // 菜单还没拉回来（刚登录那一瞬间）：先放行，等 HomeView 拉到菜单就好了
  const raw = sessionStorage.getItem("menuPaths");
  if (!raw) {
    return next();
  }

  const allowList = JSON.parse(raw);
  if (allowList.includes(to.path)) {
    return next();
  }

  // 没权限：提示 + 回欢迎页
  ElMessage({
    type: "warning",
    message: "你没有访问该页面的权限",
  });
  return next("/welcome");
});
