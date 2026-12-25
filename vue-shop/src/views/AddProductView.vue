<template>
  <el-breadcrumb :separator-icon="ArrowRight">
    <el-breadcrumb-item :to="{ path: '/' }">Home</el-breadcrumb-item>
    <el-breadcrumb-item>商品管理</el-breadcrumb-item>
    <el-breadcrumb-item>添加商品</el-breadcrumb-item>
  </el-breadcrumb>

  <el-card class="box-card">
    <!-- 步骤条 -->
    <el-alert
      title="下面输入要《添加商品》的信息"
      type="info"
      center
      show-icon
    />
    <el-steps :active="active" finish-status="success" align-center>
      <el-step title="基本信息" />
      <el-step title="商品静态属性" />
      <el-step title="商品动态属性" />
      <el-step title="商品图片" />
      <el-step title="商品内容" />
      <el-step title="完成" />
    </el-steps>

    <!-- 左侧标签页，与步骤条联动 -->
    <el-tabs
      v-model="active"
      tab-position="left"
      class="el-tabs"
      :before-leave="beforeLeave"
    >
      <!-- ① 基本信息：el-form 放在 tab-pane 里面 -->
      <el-tab-pane label="基本信息" :name="0">
        <el-form
          :model="addForm"
          ref="addFormRef"
          :rules="addFormRules"
          label-width="100px"
        >
          <el-form-item label="商品名称" prop="name">
            <el-input v-model="addForm.name" />
          </el-form-item>
          <el-form-item label="商品价格" prop="price">
            <el-input v-model="addForm.price" />
          </el-form-item>
          <el-form-item label="商品库存" prop="number">
            <el-input v-model="addForm.number" />
          </el-form-item>
          <el-form-item label="商品权重" prop="weight">
            <el-input v-model="addForm.weight" />
          </el-form-item>
          <el-form-item label="商品分类" prop="cid_three">
            <el-cascader
              :options="options.data"
              :props="props"
              separator="  >  "
              clearable
              v-model="options.selectID"
              @change="changeSelect"
              style="width: 300px"
            />
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <!-- ② 静态属性：一个属性一个输入框 -->
      <el-tab-pane label="商品静态属性" :name="1">
        <el-empty
          v-if="!attrData.static.length"
          description="该分类没有静态属性"
        />
        <el-form label-width="100px">
          <el-form-item
            v-for="s in attrData.static"
            :key="s.id"
            :label="s.name"
          >
            <el-input v-model="s.checked" style="width: 300px" />
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <!-- ③ 动态属性：选项来自 d.val，勾选结果存 d.checked -->
      <el-tab-pane label="商品动态属性" :name="2">
        <el-empty
          v-if="!attrData.dynamic.length"
          description="该分类没有动态属性"
        />
        <el-form label-width="100px">
          <el-form-item
            v-for="d in attrData.dynamic"
            :key="d.id"
            :label="d.name"
          >
            <el-checkbox-group v-model="d.checked">
              <el-checkbox v-for="(v, i) in d.val" :key="i" :value="v" border>{{
                v
              }}</el-checkbox>
            </el-checkbox-group>
          </el-form-item>
        </el-form>
      </el-tab-pane>

      <!-- ④ 图片 -->
      <el-tab-pane label="商品图片" :name="3">
        <el-upload
          v-model:file-list="fileList"
          class="upload-demo"
          :action="base.baseUrl + base.upload_img"
          list-type="picture"
          :on-success="handleSuccess"
          :on-remove="handleRemove"
          :on-preview="handlePreview"
        >
          <el-button type="primary">上传图片</el-button>
        </el-upload>
      </el-tab-pane>

      <!-- ⑤ 内容 -->
      <el-tab-pane label="商品内容" :name="4">
        <EditorComponent @onDataEvent="getDataHandler" />
        <el-button type="primary" style="margin-top: 10px" @click="addProduct"
          >添加商品</el-button
        >
      </el-tab-pane>
    </el-tabs>
  </el-card>
</template>

<script setup>
import { ArrowRight } from "@element-plus/icons-vue";
import { ref, reactive, onMounted } from "vue";
import { useRouter } from "vue-router";
import api from "@/api/index.js";
import { ElMessage } from "element-plus";
import base from "@/api/base";

const active = ref(0);
// 表单对象
const addForm = reactive({
  name: "",
  price: "",
  number: "",
  weight: "",
  cid_one: null,
  cid_two: null,
  cid_three: null,
  pics: [],
  introduce: null,
  attrs_static: [],
  attrs_dynamic: [],
});

// 定义路由对象
const router = useRouter();

// 提交表单
const addProduct = () => {
  // 先校验表单（基本信息）
  addFormRef.value.validate((valid) => {
    if (!valid) {
      ElMessage({ type: "warning", message: "请完善商品基本信息" });
      return;
    }

    // 绑定属性信息到 addForm
    addForm.attrs_dynamic = attrData.dynamic;
    addForm.attrs_static = attrData.static;

    // 价格/库存/权重转数字（el-input 得到的是字符串）
    addForm.price = Number(addForm.price);
    addForm.number = Number(addForm.number);
    addForm.weight = Number(addForm.weight);

    console.log(addForm);

    // 提交
    api
      .add_product(addForm)
      .then((res) => {
        console.log(res);
        if (res.data.status === 200) {
          ElMessage({
            type: "success",
            message: res.data.msg || "添加商品成功",
          });
          // 跳转到商品列表页
          router.push("/product_list");
        } else {
          ElMessage({
            type: "warning",
            message: res.data.msg || "添加商品失败",
          });
        }
      })
      .catch((err) => {
        console.error("提交商品失败:", err);
        ElMessage({ type: "error", message: "提交失败，请稍后重试" });
      });
  });
};

// 校验规则
const addFormRules = reactive({
  name: [
    { required: true, message: "请输入商品名称", trigger: "blur" },
    { min: 2, max: 10, message: "长度在 2 到 10 个字符", trigger: "blur" },
  ],
  price: [
    { required: true, message: "请输入商品价格", trigger: "blur" },
    {
      type: "number",
      message: "请输入数字值",
      trigger: "blur",
      transform: (value) => Number(value),
    },
  ],
  number: [
    { required: true, message: "请输入商品库存", trigger: "blur" },
    {
      type: "number",
      message: "请输入数字值",
      trigger: "blur",
      transform: (value) => Number(value),
    },
  ],
  weight: [
    { required: true, message: "请输入商品权重", trigger: "blur" },
    {
      type: "number",
      message: "请输入数字值",
      trigger: "blur",
      transform: (value) => Number(value),
    },
  ],
});
// 商品属性数据：静态一个输入框，动态一组复选框
const attrData = reactive({
  static: [],
  dynamic: [],
});
// 记录已经把哪个分类的属性加载过了
const loadedCid = ref(null);

// 加载某分类下的静态/动态属性，并给每条补一个 checked 用来存用户填/选的值
const getAttr = (cid, type) => {
  api.get_attr_by_category(cid, type).then((res) => {
    if (res.data.status !== 200) return;
    attrData[type] = res.data.data.map((a) => ({
      ...a,
      checked: type === "static" ? "" : [],
    }));
  });
};

// 表单引用
const addFormRef = ref(null);

// 级联器数据
const options = reactive({
  data: [],
  selectID: [], // 改成数组，和级联器路径值类型一致
});

// 级联器字段映射
const props = {
  expandTrigger: "hover",
  label: "name",
  value: "id",
  children: "children", // 关键：子节点字段
  checkStrictly: true, // 允许选任意级（商品挂三级，建议加）
};

onMounted(() => {
  get_category();
});

// 选分类回调：存一/二/三级 id
const changeSelect = (value) => {
  if (value && value.length === 3) {
    addForm.cid_one = value[0];
    addForm.cid_two = value[1];
    addForm.cid_three = value[2];
  } else {
    addForm.cid_one = null;
    addForm.cid_two = null;
    addForm.cid_three = null;
  }

  // 换了分类，之前填的属性全部作废，允许重新加载
  attrData.static = [];
  attrData.dynamic = [];
  loadedCid.value = null;
};

// 获取三级分类树
const get_category = () => {
  api.get_category(3).then((res) => {
    if (res.data.status === 200) {
      options.data = res.data.data;
    }
  });
};

// 只在换了分类时才真正请求，避免每次切页签都覆盖用户已填的值
const loadAttrs = (cid) => {
  if (loadedCid.value === cid) return; // 同一个分类，直接复用现成的
  loadedCid.value = cid;
  getAttr(cid, "static");
  getAttr(cid, "dynamic");
};

// 标签切换前校验：必须选到三级分类
const beforeLeave = (activeName, oldActiveName) => {
  if (options.selectID && options.selectID.length === 3) {
    loadAttrs(options.selectID[2]);
    return true;
  }

  ElMessage({
    type: "warning",
    message: "请选择商品分类",
  });
  return false;
};

// 上传图片的数据对象（el-upload 的 v-model:file-list）
const fileList = ref([]);

// 上传成功回调
const handleSuccess = (response, uploadFile, uploadFiles) => {
  //console.log(response, uploadFile, uploadFiles);
  if (response.status === 200) {
    // 提示上传成功
    ElMessage({
      type: "success",
      message: "上传图片成功",
    });
    // 关键：把后端返回的图片路径存到商品表单
    // response.data.url 形如 /static/uploads/xxx.png
    addForm.pics.push(response.data.path);
    // 若是小图单独处理，可抽成参数或另写回调
  } else {
    ElMessage({
      type: "warning",
      message: "上传图片失败",
    });
  }
};
// 删除图片
const handleRemove = (uploadFile, uploadFiles) => {
  // 容错：response 可能不存在或结构不同
  const removePath =
    uploadFile?.response?.data?.path || uploadFile?.response?.data?.url;
  if (!removePath) return;

  // 获取要删除的图片索引
  const index = addForm.pics.indexOf(removePath);
  console.log("删除前的列表:", addForm.pics);
  console.log("要删除的索引:", index);

  // 找到才删，避免 indexOf 返回 -1 时 splice(-1,1) 误删最后一项
  if (index !== -1) {
    addForm.pics.splice(index, 1);
  }
  console.log("删除后的列表:", addForm.pics);
};
// 点图片预览
const handlePreview = (file) => {
  const url = file.response?.data?.url
    ? base.baseUrl + file.response.data.url
    : file.url;
  window.open(url);
};

// 编辑器内容变化 → 存进表单的 introduce
const getDataHandler = (data) => {
  addForm.introduce = data;
};
</script>

<style scoped>
.box-card {
  margin-top: 20px;
}
.el-tabs {
  margin-top: 20px;
}
</style>
