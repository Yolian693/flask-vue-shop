<template>
  <el-breadcrumb :separator-icon="ArrowRight">
    <el-breadcrumb-item :to="{ path: '/' }">Home</el-breadcrumb-item>
    <el-breadcrumb-item>权限管理</el-breadcrumb-item>
    <el-breadcrumb-item>角色列表</el-breadcrumb-item>
  </el-breadcrumb>

  <el-card class="box-card">
    <el-row>
      <el-button type="primary" :icon="CirclePlus" @click="openRoleDialog()"
        >增加角色</el-button
      >
    </el-row>

    <el-row>
      <el-table :data="tableData.authorList" stripe class="table">
        <!-- 展开列：显示该角色的权限菜单 -->
        <el-table-column type="expand">
          <template #default="scope">
            <div
              v-for="(m, i) in scope.row.menus"
              :key="m.id"
              class="menu-row"
              :class="{ top: i === 0 }"
            >
              <!-- 一级权限：点 × 才删除，点标签本身不删 -->
              <el-tag closable @close="removeMenu(scope.row, m.id)">{{
                m.name
              }}</el-tag>

              <el-icon class="arrow"><CaretRight /></el-icon>

              <!-- 二级权限 -->
              <div class="children">
                <el-tag
                  v-for="cm in m.children"
                  :key="cm.id"
                  type="success"
                  closable
                  @close="removeMenu(scope.row, cm.id)"
                  >{{ cm.name }}</el-tag
                >
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="id" label="id" width="50" />
        <el-table-column prop="name" label="名称" />
        <el-table-column prop="desc" label="详情" />
        <el-table-column label="账号数" width="90" align="center">
          <template #default="scope">
            <el-tag :type="scope.row.user_count > 0 ? 'warning' : 'info'">
              {{ scope.row.user_count || 0 }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作">
          <template #default="scope">
            <el-button
              type="primary"
              size="small"
              @click="openRoleDialog(scope.row)"
              >编辑</el-button
            >
            <el-button
              type="primary"
              size="small"
              @click="showMenuDialog(scope.row)"
              >分配权限</el-button
            >
            <el-tooltip
              :disabled="!scope.row.user_count"
              :content="`该角色下还有 ${scope.row.user_count} 个账号，无法删除`"
              placement="top"
            >
              <span>
                <el-button
                  type="danger"
                  size="small"
                  :disabled="scope.row.user_count > 0"
                  @click="delRole(scope.row)"
                  >删除</el-button
                >
              </span>
            </el-tooltip>
          </template>
        </el-table-column>
      </el-table>
    </el-row>
  </el-card>
  <el-dialog
    v-model="menuDialogVisible"
    title="分配权限"
    width="40%"
    :before-close="handleClose"
  >
    <el-tree
      show-checkbox
      :data="menuList"
      :props="menuProps"
      node-key="id"
      ref="treeRef"
      default-expand-all
      @node-click="handleNodeClick"
    />
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="menuDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitMenu">确定</el-button>
      </span>
    </template>
  </el-dialog>
  <el-dialog v-model="roleDialogVisible" :title="roleDialogTitle" width="420px">
    <el-form
      :model="roleForm"
      :rules="roleRules"
      ref="roleFormRef"
      label-width="80px"
    >
      <el-form-item label="角色名称" prop="name">
        <el-input v-model="roleForm.name" />
      </el-form-item>
      <el-form-item label="角色描述">
        <el-input v-model="roleForm.desc" type="textarea" :rows="2" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="roleDialogVisible = false">取消</el-button>
      <el-button type="primary" @click="submitRole">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ArrowRight, CirclePlus } from "@element-plus/icons-vue";
import { ref, reactive, onMounted, nextTick, computed } from "vue";
import api from "@/api/index.js";

/* ---------------- 角色表格 ---------------- */
const tableData = reactive({
  authorList: [],
});

const getAuthorList = () => {
  api.get_role_list().then((res) => {
    tableData.authorList = res.data.data;
  });
};

/* ---------------- 菜单树 ---------------- */
const menuList = ref([]);
const menuProps = { children: "children", label: "name" };
const treeRef = ref(null);
const menuDialogVisible = ref(false);
const rid = ref(null);
const keyList = ref([]);

const getMenuList = () => {
  api.get_menu().then((res) => {
    menuList.value = res.data.data; // ref 必须 .value 才能整体赋值
  });
};

/* ---------------- 删除角色的某个权限 ---------------- */
const removeMenu = (row, mid) => {
  ElMessageBox.confirm("确实要删除该角色的权限吗？", "提示", {
    confirmButtonText: "确认",
    cancelButtonText: "取消",
    type: "warning",
  })
    .then(async () => {
      const res = await api.del_role_menu(row.id, mid); // 后端是 DELETE
      if (res.data.status === 200) {
        ElMessage({ type: "success", message: "删除成功!" });
        getAuthorList();
      } else {
        ElMessage({ type: "error", message: res.data.msg || "删除失败" });
      }
    })
    .catch(() => {
      ElMessage({ type: "info", message: "已取消删除" });
    });
};

/* ---------------- 弹窗开关 ---------------- */
const showMenuDialog = (row) => {
  rid.value = row.id;
  keyList.value = [];
  // 只收集二级菜单 id，一级会自动变成"半选"，提交时一起带上
  (row.menus || []).forEach((item) => {
    (item.children || []).forEach((citem) => keyList.value.push(citem.id));
  });

  menuDialogVisible.value = true;
  // 等弹窗里的树渲染出来再设置勾选
  nextTick(() => {
    treeRef.value && treeRef.value.setCheckedKeys(keyList.value);
  });
};

const handleClose = (done) => {
  // 关闭前清空勾选，避免下次打开残留上一个角色的
  treeRef.value && treeRef.value.setCheckedKeys([]);
  done();
};

/* ---------------- 提交权限 ---------------- */
const submitMenu = () => {
  // 全选节点 + 半选的父节点，一起提交
  const checked = treeRef.value.getCheckedKeys();
  const half = treeRef.value.getHalfCheckedKeys();
  const mids = [...checked, ...half].join(",");

  api.set_menu(rid.value, mids).then((res) => {
    if (res.data.status === 200) {
      ElMessage({ type: "success", message: "分配权限成功" });
      getAuthorList();
      menuDialogVisible.value = false;
    } else {
      ElMessage({ type: "error", message: res.data.msg || "分配权限失败" });
    }
  });
};

/* ---------------- 角色增删改 ---------------- */
const roleDialogVisible = ref(false);
const roleFormRef = ref(null);
const roleForm = reactive({ id: null, name: "", desc: "" });
const roleRules = reactive({
  name: [
    { required: true, message: "请输入角色名称", trigger: "blur" },
    { min: 2, max: 12, message: "长度 2~12 个字符", trigger: "blur" },
  ],
});

// 标题跟着模式变：有 id 就是编辑
const roleDialogTitle = computed(() => (roleForm.id ? "编辑角色" : "增加角色"));

// 打开弹窗：传 row = 编辑，不传 = 新增
const openRoleDialog = (row = null) => {
  if (row) {
    roleForm.id = row.id;
    roleForm.name = row.name;
    roleForm.desc = row.desc || "";
  } else {
    roleForm.id = null;
    roleForm.name = "";
    roleForm.desc = "";
  }
  roleDialogVisible.value = true;
};

// 提交：有 id 走 PUT，没 id 走 POST
const submitRole = () => {
  roleFormRef.value.validate((valid) => {
    if (!valid) return;

    const params = { name: roleForm.name, desc: roleForm.desc };
    const req = roleForm.id
      ? api.edit_role(roleForm.id, params)
      : api.add_role(params);

    req
      .then((res) => {
        if (res.data.status === 200) {
          ElMessage({
            type: "success",
            message: roleForm.id ? "修改成功" : "添加成功",
          });
          roleDialogVisible.value = false;
          getAuthorList();
        } else {
          ElMessage({ type: "error", message: res.data.msg || "操作失败" });
        }
      })
      .catch(() => ElMessage({ type: "error", message: "请求失败" }));
  });
};

// 删除角色
const delRole = (row) => {
  ElMessageBox.confirm(`确实要删除角色「${row.name}」吗？`, "提示", {
    confirmButtonText: "确认",
    cancelButtonText: "取消",
    type: "warning",
  })
    .then(async () => {
      const res = await api.del_role(row.id);
      if (res.data.status === 200) {
        ElMessage({ type: "success", message: "删除成功" });
        getAuthorList();
      } else {
        ElMessage({ type: "error", message: res.data.msg || "删除失败" });
      }
    })
    .catch((err) => {
      // 取消按钮是静默的，只有真正的请求错误才提示
      if (err !== "cancel" && err !== "close") {
        ElMessage({
          type: "error",
          message: err?.response?.data?.msg || "请求失败，请稍后重试",
        });
      }
    });
};

onMounted(() => {
  getAuthorList();
  getMenuList();
});
</script>

<style scoped>
.box-card {
  margin-top: 20px;
}
.menu-row {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 0 8px 100px;
  border-bottom: 1px solid #eee;
}
.menu-row.top {
  border-top: 1px solid #eee;
}
.arrow {
  color: #909399;
  flex-shrink: 0;
}
.children {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.margin-t15 {
  margin-top: 15px;
}
</style>
