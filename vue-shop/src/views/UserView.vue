<template>
  <el-breadcrumb :separator-icon="ArrowRight">
    <el-breadcrumb-item :to="{ path: '/' }">Home</el-breadcrumb-item>
    <el-breadcrumb-item>用户管理</el-breadcrumb-item>
    <el-breadcrumb-item>用户列表</el-breadcrumb-item>
  </el-breadcrumb>

  <el-card class="box-card">
    <el-row :gutter="12">
      <el-col :span="8">
        <el-input
          v-model="user_data.queryName"
          placeholder="输入要搜索的账号"
          class="input-with-select"
        >
          <template #append>
            <el-button :icon="Search" @click="searchUser" />
          </template>
        </el-input>
      </el-col>
      <el-col :span="1">
        <el-button
          type="primary"
          :icon="CirclePlus"
          @click="addDialogVisible = true"
          >增加用户</el-button
        >
      </el-col>
    </el-row>

    <el-row>
      <el-table :data="user_data.tableData" stripe class="table">
        <el-table-column prop="id" label="id" width="50" />
        <el-table-column prop="name" label="账号" width="100" />
        <el-table-column prop="nick_name" label="昵称" width="100" />
        <el-table-column prop="phone" label="手机号" />
        <el-table-column prop="email" label="邮箱" />
        <el-table-column prop="role_name" label="角色" />
        <el-table-column label="操作">
          <template #default="scope">
            <el-button
              size="small"
              @click="handleEdit(scope.$index, scope.row)"
            >
              Edit
            </el-button>
            <el-button
              size="small"
              type="danger"
              @click="handleDelete(scope.$index, scope.row)"
              >Delete
            </el-button>
            <el-button
              size="small"
              type="success"
              @click="handleRest(scope.$index, scope.row)"
              >Reset
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-row>
    <el-pagination
      v-model:current-page="user_data.pageNum"
      v-model:page-size="user_data.pageSize"
      :page-sizes="pageSizes"
      :small="small"
      :disabled="disabled"
      :background="background"
      layout="total, sizes, prev, pager, next, jumper"
      :total="user_data.total"
      @size-change="handleSizeChange"
      @current-change="handleCurrentChange"
      class="table"
    />
  </el-card>
  <!-- 增加用户对话框 -->
  <el-dialog
    v-model="addDialogVisible"
    title="增加用户"
    :before-close="addFormRest"
  >
    <!-- 增加用户页面规则验证-->
    <el-form
      :model="user_form"
      :rules="user_rules"
      ref="addFormRef"
      label-width="80px"
    >
      <el-form-item label="用户名" :label-width="formLabelWidth" prop="name">
        <el-input v-model="user_form.name" autocomplete="off" />
      </el-form-item>
      <el-form-item label="密码" :label-width="formLabelWidth" prop="pwd">
        <el-input v-model="user_form.pwd" autocomplete="off" />
      </el-form-item>
      <el-form-item
        label="确认密码"
        :label-width="formLabelWidth"
        prop="real_pwd"
      >
        <el-input v-model="user_form.real_pwd" autocomplete="off" />
      </el-form-item>
      <el-form-item label="昵称" :label-width="formLabelWidth" prop="nick_name">
        <el-input v-model="user_form.nick_name" autocomplete="off" />
      </el-form-item>
      <el-form-item label="手机号" :label-width="formLabelWidth" prop="phone">
        <el-input v-model="user_form.phone" autocomplete="off" />
      </el-form-item>
      <el-form-item label="邮箱" :label-width="formLabelWidth" prop="email">
        <el-input v-model="user_form.email" autocomplete="off" />
      </el-form-item>
      <el-form-item label="角色" :label-width="formLabelWidth" prop="role_id">
        <el-select
          v-model="user_form.role_id"
          placeholder="请选
择角色"
        >
          <el-option
            :label="r.name"
            :value="r.id"
            v-for="r in roles"
            :key="r.id"
          />
        </el-select>
      </el-form-item>
    </el-form>
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="addFormRest">取消</el-button>
        <el-button type="primary" @click="addUser(addFormRef)">确定</el-button>
      </span>
    </template>
  </el-dialog>

  <!-- 编辑用户 -->
  <el-dialog v-model="editDialogVisible" title="修改用户">
    <el-form :model="edit_form" :rules="edit_rules" ref="editFormRef">
      <el-form-item label="用户名" :label-width="formLabelWidth" prop="name">
        <el-input v-model="edit_form.name" autocomplete="off" disabled />
      </el-form-item>
      <el-form-item label="昵称" :label-width="formLabelWidth" prop="nick_name">
        <el-input v-model="edit_form.nick_name" autocomplete="off" />
      </el-form-item>
      <el-form-item label="手机号" :label-width="formLabelWidth" prop="phone">
        <el-input v-model="edit_form.phone" autocomplete="off" />
      </el-form-item>
      <el-form-item label="邮箱" :label-width="formLabelWidth" prop="email">
        <el-input v-model="edit_form.email" autocomplete="off" />
      </el-form-item>
      <el-form-item label="角色" :label-width="formLabelWidth" prop="role_id">
        <el-select v-model="edit_form.role_id" placeholder="请选择角色">
          <el-option
            :label="r.name"
            :value="r.id"
            v-for="r in roles"
            :key="r.id"
          />
        </el-select>
      </el-form-item>
    </el-form>
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="editUser(editFormRef)"
          >确定</el-button
        >
      </span>
    </template>
  </el-dialog>
  <!-- 删除用户 -->
  <el-dialog v-model="deleteDialogVisible" title="删除用户">
    <span>
      确定删除账号:{{ remove_user.name }}，昵称:{{ remove_user.nick_name }}
      的用户吗？
    </span>
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="deleteDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="deleteUser">确定</el-button>
      </span>
    </template>
  </el-dialog>
  <!-- 重置密码 -->
  <el-dialog v-model="resetDialogVisible" title="密码重置">
    <span>
      确定重置账号:{{ reset_user.name }}，昵称:{{ reset_user.nick_name }}
      的用户吗？
    </span>
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="resetDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="resetPassword">确定</el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup>
import { ArrowRight, Search, CirclePlus } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";
import api from "@/api/index.js";
import { onMounted, reactive, ref } from "vue";

//增加获取用户列表逻辑
const user_form = reactive({
  name: "",
  pwd: "",
  real_pwd: "",
  nick_name: "",
  phone: "",
  email: "",
  role_id: "",
});
// 表格与分页数据
const user_data = reactive({
  tableData: [],
  total: 0,
  pageNum: 1,
  pageSize: 3,
  queryName: "",
});

const pageSizes = [2, 3, 5, 10];
// 新增表单相关
const addDialogVisible = ref(false);
const addFormRef = ref(null);

//编辑用户
const editDialogVisible = ref(false);
const editFormRef = ref(null);
const edit_form = reactive({
  id: null, // 用来记录当前要修改哪个用户
  name: null,
  nick_name: null,
  phone: null,
  email: null,
  role_id: null,
});
// 获取用户列表
const get_user_list = () => {
  let params = {
    pnum: user_data.pageNum,
    psize: user_data.pageSize,
    name: user_data.queryName,
  };
  api
    .get_user_list(params)
    .then((res) => {
      //更新用户列表数据
      user_data.tableData = res.data.data.data;
      //更新分页数据总数
      user_data.total = res.data.data.total;
    })
    .catch((err) => {
      console.error("获取用户列表失败:", err.response?.status, err.config?.url);
    });
};
// 角色列表
const roles = ref([]);

const get_role_list = () => {
  api.get_role_list().then((res) => {
    roles.value = res.data.data;
  });
};

const handleSizeChange = (val) => {
  user_data.pageSize = val;
  user_data.pageNum = 1; // 每页条数变了总页数就变了，必须回第 1 页
  get_user_list();
};

const handleCurrentChange = (val) => {
  user_data.pageNum = val;
  get_user_list();
};

const searchUser = () => {
  user_data.pageNum = 1;
  get_user_list();
};

// 关闭并重置新增表单
const addFormRest = () => {
  // 重置表单
  addFormRef.value.resetFields();
  // 关闭对话框
  addDialogVisible.value = false;
};

// 添加用户
const addUser = (formRef) => {
  formRef.validate((valid) => {
    if (!valid) {
      console.log("验证失败");
      return false;
    }
    api
      .add_user(user_form)
      .then((res) => {
        if (res.data.status === 200) {
          ElMessage({
            message: res.data.msg,
            type: "success",
          });
          addFormRest();
          get_user_list();
        } else {
          ElMessage.warning(res.data.msg);
        }
      })
      .catch((err) => {
        ElMessage.error(err?.response?.data?.msg || "添加失败");
      });
  });
};

// 编辑用户
const handleEdit = (index, row) => {
  // 打开弹窗前，先取到用户详情并回填
  api.get_user_by_id(row.id).then((res) => {
    edit_form.id = res.data.data.id;
    edit_form.name = res.data.data.name;
    edit_form.nick_name = res.data.data.nick_name;
    edit_form.phone = res.data.data.phone;
    edit_form.email = res.data.data.email;
    edit_form.role_id = res.data.data.role_id || null;
    // 显示编辑对话框
    editDialogVisible.value = true;
  });
};

// 关闭并重置编辑表单
const editFormRest = () => {
  editFormRef.value?.resetFields();
  editDialogVisible.value = false;
};

// 提交编辑
const editUser = (formRef) => {
  formRef.validate((valid) => {
    if (!valid) return false;
    api
      .edit_user(edit_form.id, edit_form)
      .then((res) => {
        if (res.data.status === 200) {
          ElMessage.success(res.data.msg || "修改成功");
          editFormRest();
          get_user_list();
        } else {
          ElMessage.warning(res.data.msg);
        }
      })
      .catch((err) => {
        ElMessage.error(err?.response?.data?.msg || "修改失败");
      });
  });
};
const deleteDialogVisible = ref(false);

const remove_user = reactive({
  id: null,
  name: null,
  nick_name: null,
});

// 删除用户控制器：把当前行要展示的信息拿出来，然后打开确认弹窗
const handleDelete = (index, row) => {
  remove_user.id = row.id;
  remove_user.name = row.name;
  remove_user.nick_name = row.nick_name;
  deleteDialogVisible.value = true;
};

// 删除用户操作：确认后真正请求后端
const deleteUser = () => {
  api
    .delete_user(remove_user.id)
    .then((res) => {
      // 注意：axios 的响应对象是 res，后端业务数据在 res.data 里
      if (res.data.status === 200) {
        ElMessage({
          message: res.data.msg,
          type: "success",
        });
        deleteDialogVisible.value = false;
        get_user_list();
      } else {
        ElMessage.warning(res.data.msg);
      }
    })
    .catch((err) => {
      ElMessage.error(err?.response?.data?.msg || "删除失败");
    });
};

onMounted(() => {
  get_user_list();
  get_role_list();
});

const small = ref(false);
const disabled = ref(false);
const background = ref(true);

// 定义验证确认密码的规则
const validatePass2 = (rule, value, callback) => {
  if (value === "") {
    callback(new Error("请输入确认密码"));
  } else if (value !== user_form.pwd) {
    callback(new Error("2次密码不匹配!"));
  } else {
    callback();
  }
};

const validatePhone = (rule, value, callback) => {
  if (value === "") {
    callback(new Error("请输入手机号"));
  } else if (!/^1[3456789]\d{9}$/.test(value)) {
    callback(new Error("手机号格式不正确!"));
  } else {
    callback();
  }
};

const validateEmail = (rule, value, callback) => {
  if (value === "") {
    callback(new Error("请输入邮箱"));
  } else if (
    !/^([a-zA-Z0-9_-])+@([a-zA-Z0-9_-])+(\.([a-zA-Z0-9_-])+)+$/i.test(value)
  ) {
    callback(new Error("邮箱格式不正确!"));
  } else {
    callback();
  }
};

// 用来校验用户表单数据
const user_rules = reactive({
  name: [
    { required: true, message: "请输入用户名", trigger: "blur" },
    { min: 2, max: 20, message: "长度在 2 到 20 个字符", trigger: "blur" },
  ],
  pwd: [
    { required: true, message: "请输入密码", trigger: "blur" },
    { min: 3, max: 20, message: "长度在 3 到 20 个字符", trigger: "blur" },
  ],
  real_pwd: [
    { required: true, message: "请输入确认密码", trigger: "blur" },
    { validator: validatePass2, trigger: "blur" },
  ],
  nick_name: [
    { required: true, message: "请输入昵称", trigger: "blur" },
    { min: 1, max: 20, message: "长度在 1 到 20 个字符", trigger: "blur" },
  ],
  phone: [{ validator: validatePhone, trigger: "blur" }],
  email: [{ validator: validateEmail, trigger: "blur" }],
});

//重置密码
const resetDialogVisible = ref(false);

const reset_user = reactive({
  id: null,
  name: null,
  nick_name: null,
});

// 显示重置密码对话框
const handleRest = (index, row) => {
  reset_user.id = row.id;
  reset_user.name = row.name;
  reset_user.nick_name = row.nick_name;
  resetDialogVisible.value = true;
};

// 重置密码操作
const resetPassword = () => {
  // 请求重置密码的API调用
  api
    .reset_user_password(reset_user.id)
    .then((res) => {
      // 注意：axios 响应对象是 res，业务数据在 res.data 里
      if (res.data.status === 200) {
        ElMessage({
          message: res.data.msg,
          type: "success",
        });
        resetDialogVisible.value = false;
        get_user_list();
      } else {
        ElMessage.warning(res.data.msg);
      }
    })
    .catch((err) => {
      ElMessage.error(err?.response?.data?.msg || "重置密码失败");
    });
};
</script>

<style scoped>
.box-card {
  margin-top: 20px;
}
.table {
  margin-top: 10px;
}
</style>
