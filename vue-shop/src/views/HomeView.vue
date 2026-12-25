<template>
  <div class="common-layout container">
    <el-container class="container">
      <el-header class="header">
        <div class="logo">
          <img src="../assets/logo.png" alt="" />
          <span>电商后台管理系统</span>
        </div>
        <div class="user">
          <el-button @click="logout" type="success" plain>退出</el-button>
          <!-- <el-button type="primary" plain @click="test">测试</el-button> -->
        </div>
      </el-header>
      <el-container>
        <el-aside class="aside">
          <el-menu
            active-text-color="#ffd04b"
            background-color="#001529"
            class="el-menu-vertical-demo"
            :default-active="$route.path"
            text-color="#fff"
            unique-opened
            router
          >
            <el-sub-menu
              v-for="(item, index) in menuList.menus"
              :key="item.id"
              :index="String(item.id)"
            >
              <template #title>
                <el-icon>
                  <component :is="menuList.icons[item.id]" />
                </el-icon>
                <span>{{ item.name }}</span>
              </template>

              <el-menu-item
                v-for="childItem in item.children || []"
                :key="childItem.path"
                :index="childItem.path"
              >
                {{ childItem.name }}
              </el-menu-item>
            </el-sub-menu>
          </el-menu>
        </el-aside>
        <el-main> <router-view /> </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { useRouter } from "vue-router";
import { onMounted, reactive } from "vue";
import api from "@/api/index.js";
// 导入api接口
const menuList = reactive({
  menus: [],
  icons: {
    1: "User",
    2: "Tools",
    3: "Goods",
    4: "Shop",
    5: "PieChart",
  },
});
const router = useRouter();
//当Dom元素加载完，调用
onMounted(() => {
  get_menu();
});
// 退出登录
const logout = () => {
  // 退出登录，从sessionStorage中移除token
  sessionStorage.removeItem("token");
  sessionStorage.removeItem("menuPaths"); // ← 新增
  // 跳转到登录页面
  router.push("/login");
};
// 获取"我有权限的"菜单，并把可访问路径存起来给路由守卫用
const get_menu = () => {
  api.get_user_menus().then((res) => {
    if (res.data.status !== 200) return;

    menuList.menus = res.data.data || [];

    // 收集所有二级菜单路径：['/product_list', '/order_list', ...]
    const paths = [];
    menuList.menus.forEach((m) => {
      (m.children || []).forEach((c) => paths.push(c.path));
    });
    sessionStorage.setItem("menuPaths", JSON.stringify(paths));
  });
};
</script>

<style scoped>
.header {
  background-color: #fff;
  box-shadow: 0 0 5px rgba(0, 0, 0, 0.3);
  font-size: 20px;
  color: #999;
  height: 50px;
  width: 100%;
}
.logo {
  float: left;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.logo img {
  width: 50px;
  height: 30px;
  margin-right: 10px;
}
.user {
  float: right;
  display: flex;
  justify-content: center;
  align-items: center;
  height: 50px;
}
.aside {
  width: 200px;
  background-color: #304156;
}
.container {
  height: 100%;
}
</style>
