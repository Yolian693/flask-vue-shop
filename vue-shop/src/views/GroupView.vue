<template>
  <el-breadcrumb :separator-icon="ArrowRight">
    <el-breadcrumb-item :to="{ path: '/' }">Home</el-breadcrumb-item>
    <el-breadcrumb-item>商品管理</el-breadcrumb-item>
    <el-breadcrumb-item>分类列表</el-breadcrumb-item>
  </el-breadcrumb>

  <el-card class="box-card">
    <el-row>
      <el-button type="primary" :icon="CirclePlus" @click="openAddDialog"
        >添加分类</el-button
      >
    </el-row>
    <el-row>
      <el-table
        :data="tableData.data"
        style="width: 100%; margin-bottom: 20px"
        row-key="id"
        border
        default-expand-all
      >
        <el-table-column prop="id" label="ID" sortable />
        <el-table-column prop="name" label="分类名称" sortable />
        <el-table-column prop="level" label="分类等级" sortable>
          <template #default="scope">
            <el-tag v-if="scope.row.level == 1" type="success">一级分类</el-tag>
            <el-tag v-else-if="scope.row.level == 2" type="primary"
              >二级分类</el-tag
            >
            <el-tag v-else-if="scope.row.level == 3" type="warning"
              >三级分类</el-tag
            >
          </template>
        </el-table-column>
        <el-table-column label="操作">
          <template #default="scope">
            <el-button type="primary" size="small" :icon="Edit">编辑</el-button>
            <el-button type="danger" size="small" :icon="Delete"
              >删除</el-button
            >
          </template>
        </el-table-column>
      </el-table>
      <!-- 增加分类 -->
      <el-dialog v-model="addDialogVisible" title="增加分类">
        <el-form
          :model="addForm"
          :rules="addRules"
          ref="addFormRef"
          label-width="100px"
        >
          <el-form-item label="分类名称" prop="name">
            <el-input v-model="addForm.name" />
          </el-form-item>

          <el-form-item label="父类节点" prop="pid">
            <el-cascader
              v-model="value"
              :options="options.data"
              :props="props"
              @change="handleChange"
              separator="  >  "
              clearable
            />
          </el-form-item>

          <el-form-item>
            <el-button type="primary" @click="addCate">确定</el-button>
            <el-button @click="addDialogVisible = false">取消</el-button>
          </el-form-item>
        </el-form>
      </el-dialog>
    </el-row>
  </el-card>
</template>

<script setup>
import { ArrowRight, CirclePlus, Delete, Edit } from "@element-plus/icons-vue";
import { reactive, ref, onMounted } from "vue";
import api from "@/api/index.js";

// 表格数据
const tableData = reactive({
  data: [],
});

onMounted(() => {
  get_category();
  get_options();
});

// 获取分类树（默认查 3 级）
const get_category = () => {
  api
    .get_category(3)
    .then((res) => {
      if (res.data.status === 200) {
        tableData.data = res.data.data;
      } else {
        console.error("获取分类失败:", res.data.msg);
      }
    })
    .catch((err) => {
      console.error("请求分类接口出错:", err);
    });
};

// 弹窗显示
const addDialogVisible = ref(false);

// 新增表单
const addForm = reactive({
  name: "",
  pid: null, // 一级分类不选父节点时为 null
  level: 1, // 默认一级；选了父节点时再调整
});

// 校验规则
const addRules = reactive({
  name: [{ required: true, message: "请输入分类名称", trigger: "blur" }],
});

// 级联器选中值
const value = ref([]);

// 级联器字段映射
const props = {
  expandTrigger: "hover",
  label: "name",
  value: "id",
  children: "children", // 关键：告诉级联器子节点字段
  checkStrictly: true, // 允许选任意一级（父节点本身也能选）
  emitPath: true, // v-model 存完整路径数组，如 [1] 或 [1, 20]
};

// 级联器选项（分类树）
const options = reactive({
  data: [],
});

const addFormRef = ref(null);

// 打开新增弹窗
const openAddDialog = () => {
  addDialogVisible.value = true;
};

// 提交新增
const addCate = () => {
  // 校验的是"表单组件实例"，不是数据对象
  addFormRef.value.validate((valid) => {
    if (!valid) return;

    api
      .add_category(addForm)
      .then((res) => {
        if (res.data.status === 200) {
          ElMessage({ type: "success", message: "添加分类成功" });
          addDialogVisible.value = false;
          // 重置表单
          addFormRef.value.resetFields();
          addForm.pid = null;
          addForm.level = 1;
          value.value = []; // 级联器不在 el-form 里，resetFields 清不掉它
          // 刷新表格和级联器选项
          get_category();
          get_options();
        } else {
          ElMessage({ type: "error", message: res.data.msg || "添加失败" });
        }
      })
      .catch((err) => {
        console.error("添加分类请求出错:", err);
        ElMessage({ type: "error", message: "添加失败" });
      });
  });
};

// 级联器选中变化
const handleChange = (value) => {
  if (value) {
    if (value.length === 1) {
      // 选了 1 级（一级分类）作为父节点 → 新分类是 2 级
      addForm.pid = value[0];
      addForm.level = 2;
    } else if (value.length === 2) {
      // 选了 2 级路径（一级→二级）→ 新分类是 3 级
      addForm.pid = value[1];
      addForm.level = 3;
    }
  } else {
    // 没选父节点（清空）→ 新分类是 1 级
    addForm.pid = null;
    addForm.level = 1;
  }
  console.log(addForm);
};

// 获取级联器选项（只取两级：一级 + 二级，供选父节点）
const get_options = () => {
  api.get_category(2).then((res) => {
    if (res.data.status === 200) {
      options.data = res.data.data;
    }
  });
};
</script>

<style scoped>
.box-card {
  margin-top: 20px;
}
</style>
