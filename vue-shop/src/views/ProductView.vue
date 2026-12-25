<template>
  <el-breadcrumb :separator-icon="ArrowRight">
    <el-breadcrumb-item :to="{ path: '/' }">Home</el-breadcrumb-item>
    <el-breadcrumb-item>商品管理</el-breadcrumb-item>
    <el-breadcrumb-item>商品列表</el-breadcrumb-item>
  </el-breadcrumb>

  <el-card class="box-card">
    <el-row>
      <el-col :span="8">
        <el-input
          v-model="productTable.searchKey"
          placeholder="请输入要搜索的商品"
          clearable
          @clear="getProductList"
        >
          <template #append>
            <el-button :icon="Search" @click="getProductList" />
          </template>
        </el-input>
      </el-col>
      <el-col :span="4">
        <el-button type="primary" @click="addProduct">添加商品</el-button>
      </el-col>
    </el-row>

    <el-row>
      <el-table :data="productTable.data" border>
        <el-table-column type="index" width="50" />
        <el-table-column label="商品名称" prop="name" show-overflow-tooltip />
        <el-table-column label="商品价格" prop="price" width="150" />
        <el-table-column label="商品数量" prop="number" width="150" />
        <el-table-column label="商品状态" width="150">
          <template #default="scope">
            <el-tag v-if="scope.row.state === 2" type="success">已通过</el-tag>
            <el-tag v-else-if="scope.row.state === 1" type="warning"
              >审核中</el-tag
            >
            <el-tag v-else type="info">未通过</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作">
          <template #default="scope">
            <el-button
              type="primary"
              size="small"
              @click="editProduct(scope.row)"
              >编辑</el-button
            >
            <el-button type="danger" size="small" @click="delProduct(scope.row)"
              >删除</el-button
            >
          </template>
        </el-table-column>
      </el-table>
    </el-row>
  </el-card>
  <el-dialog v-model="editVisible" title="编辑商品" width="520px">
    <el-form
      :model="editForm"
      :rules="editRules"
      ref="editFormRef"
      label-width="90px"
    >
      <el-form-item label="商品名称" prop="name">
        <el-input v-model="editForm.name" type="textarea" :rows="2" />
      </el-form-item>
      <el-form-item label="商品价格" prop="price">
        <el-input v-model="editForm.price" />
      </el-form-item>
      <el-form-item label="商品库存" prop="number">
        <el-input v-model="editForm.number" />
      </el-form-item>
      <el-form-item label="商品权重">
        <el-input v-model="editForm.weight" />
      </el-form-item>
      <el-form-item label="商品状态">
        <el-select v-model="editForm.state" style="width: 100%">
          <el-option label="未通过" :value="0" />
          <el-option label="审核中" :value="1" />
          <el-option label="已通过" :value="2" />
        </el-select>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="editVisible = false">取消</el-button>
      <el-button type="primary" @click="submitEdit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ArrowRight, Search } from "@element-plus/icons-vue";
import { ref, reactive, onMounted } from "vue";
import api from "@/api/index.js";
import { useRouter } from "vue-router";

const productTable = reactive({
  data: [],
  searchKey: null,
});

const router = useRouter();

onMounted(() => {
  getProductList();
});

const getProductList = () => {
  // api 要的是字符串，直接给 searchKey（null 时它会自己拼空对象）
  api
    .get_product_list(productTable.searchKey || "")
    .then((res) => {
      if (res.data.status === 200) {
        productTable.data = res.data.data;
      } else {
        console.error("获取商品列表失败:", res.data.msg);
      }
    })
    .catch((err) => {
      console.error("请求商品列表出错:", err);
    });
};

const searchProduct = () => {
  getProductList();
};

const addProduct = () => {
  router.push("/add_product");
};

// 编辑：打开弹窗并回显
const editProduct = (row) => {
  editForm.id = row.id;
  editForm.name = row.name;
  editForm.price = row.price;
  editForm.number = row.number;
  editForm.weight = row.weight;
  editForm.state = row.state ?? 0;
  editVisible.value = true;
};

// 提交修改
const submitEdit = () => {
  editFormRef.value.validate((valid) => {
    if (!valid) return;

    api
      .update_product(editForm.id, {
        name: editForm.name,
        price: Number(editForm.price),
        number: Number(editForm.number),
        weight: Number(editForm.weight),
        state: editForm.state,
      })
      .then((res) => {
        if (res.data.status === 200) {
          ElMessage({ type: "success", message: "修改成功" });
          editVisible.value = false;
          getProductList();
        } else {
          ElMessage({ type: "error", message: res.data.msg || "修改失败" });
        }
      })
      .catch(() => ElMessage({ type: "error", message: "请求失败" }));
  });
};

// 编辑弹窗
const editVisible = ref(false);
const editFormRef = ref(null);
const editForm = reactive({
  id: null,
  name: "",
  price: "",
  number: "",
  weight: "",
  state: 2,
});
const editRules = reactive({
  name: [{ required: true, message: "请输入商品名称", trigger: "blur" }],
  price: [{ required: true, message: "请输入商品价格", trigger: "blur" }],
  number: [{ required: true, message: "请输入商品库存", trigger: "blur" }],
});

// 删除：真删
const delProduct = (row) => {
  ElMessageBox.confirm(`确实要删除商品「${row.name}」吗？`, "提示", {
    confirmButtonText: "确认",
    cancelButtonText: "取消",
    type: "warning",
  })
    .then(async () => {
      const res = await api.delete_product(row.id);
      if (res.data.status === 200) {
        ElMessage({ type: "success", message: "删除成功" });
        getProductList(); // 删完刷列表
      } else {
        ElMessage({ type: "error", message: res.data.msg || "删除失败" });
      }
    })
    .catch(() => {});
};

// 编辑器内容
const content = ref("");

// 接收编辑器回传的内容
const getDataHandler = (data) => {
  console.log(data);
  content.value = data;
};
</script>

<style scoped>
.box-card {
  margin-top: 20px;
}
</style>
