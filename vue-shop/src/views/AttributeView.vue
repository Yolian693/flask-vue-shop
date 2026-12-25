<template>
  <el-breadcrumb :separator-icon="ArrowRight">
    <el-breadcrumb-item :to="{ path: '/' }">Home</el-breadcrumb-item>
    <el-breadcrumb-item>商品管理</el-breadcrumb-item>
    <el-breadcrumb-item>属性列表</el-breadcrumb-item>
  </el-breadcrumb>

  <el-card class="box-card">
    <el-alert title="分类属性只可以选择最后一级！" type="warning" />
    <div>
      <span class="attr_title">选择分类</span>
      <el-cascader
        v-model="options.selectID"
        :options="options.data"
        :props="props"
        separator="  >  "
        clearable
        class="cascader"
        @change="changeSelect"
      />
    </div>
    <div>
      <el-tabs v-model="activeName" class="demo-tabs" @tab-click="handleClick">
        <!-- 静态属性 -->
        <el-tab-pane label="静态属性" name="static">
          <el-button
            type="primary"
            size="small"
            :disabled="isButtonVisible"
            @click="openDialog('static')"
            >添加属性</el-button
          >
          <el-table :data="attrData.static">
            <el-table-column type="index" label="序号" />
            <el-table-column label="属性名称" prop="name" />
            <el-table-column label="操作">
              <template #default="scope">
                <el-button
                  type="primary"
                  size="small"
                  @click="editAttr(scope.row)"
                  >编辑</el-button
                >
                <el-button
                  type="danger"
                  size="small"
                  @click="delAttr(scope.row)"
                  >删除</el-button
                >
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>

        <!-- 动态属性 -->
        <el-tab-pane label="动态属性" name="dynamic">
          <el-button
            type="primary"
            size="small"
            :disabled="isButtonVisible"
            @click="openDialog('dynamic')"
            >添加属性</el-button
          >

          <el-table :data="attrData.dynamic" row-key="id">
            <el-table-column type="expand"
              ><template #default="scope">
                <el-tag
                  v-for="(v, i) in scope.row.val"
                  :key="i"
                  class="e-tag"
                  closable
                  @close="closeTag(scope.row.id, scope.row.val, i)"
                  >{{ v }}</el-tag
                >
                <TagComponent @addTagEvent="getTagValue" :row="scope.row" />
              </template>
            </el-table-column>
            <el-table-column type="index" label="序号" />
            <el-table-column label="属性名称" prop="name" />
            <el-table-column label="操作" width="160">
              <template #default="scope">
                <el-button
                  type="primary"
                  size="small"
                  @click="editAttr(scope.row)"
                  >编辑</el-button
                >
                <el-button
                  type="danger"
                  size="small"
                  @click="delAttr(scope.row)"
                  >删除</el-button
                >
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </div>
  </el-card>
  <el-dialog
    :title="dialogTitle"
    width="30%"
    v-model="addDialogVisible"
    :before-close="addDialogClose"
  >
    <el-form :model="addForm" label-width="80px" :rules="addRules" ref="addRef">
      <el-form-item label="属性名" prop="name">
        <el-input v-model="addForm.name" />
      </el-form-item>

      <!-- 动态属性一般需要属性值，按需保留；静态属性可注释掉 -->
      <el-form-item v-if="currentType === 'dynamic'" label="属性值" prop="val">
        <el-input v-model="addForm.val" />
      </el-form-item>

      <el-form-item>
        <el-button type="primary" @click="submitAttr">确定</el-button>
        <el-button @click="addDialogVisible = false">取消</el-button>
      </el-form-item>
    </el-form>
  </el-dialog>
</template>

<script setup>
import { ArrowRight } from "@element-plus/icons-vue";
import { reactive, onMounted, ref, computed } from "vue";
import api from "../api";

const options = reactive({
  data: [],
  selectID: null,
});

// 级联器选中值（路径数组）
const cateValue = ref([]);

const props = {
  expandTrigger: "hover",
  label: "name",
  value: "id",
  children: "children",
  checkStrictly: true, // 允许选任意一级分类
};

const activeName = ref("static");
// 根据级联选择器的值判断按钮是否可用/显示
// 选到三级分类 → 返回 false（按钮隐藏或禁用）；否则 → true
const isButtonVisible = computed(() => {
  if (options.selectID && options.selectID.length === 3) {
    return false;
  }
  return true;
});
const attrData = reactive({
  static: [],
  dynamic: [],
});

const flag = reactive({
  static: false, // 静态属性不可以获取
  dynamic: false, // 动态属性不可以获取
});

// 弹窗显隐
const addDialogVisible = ref(false);
// 弹窗标题（静态/动态、添加/修改 动态切换）
const dialogTitle = ref("添加静态属性");
// 当前属性类型：static / dynamic（用于标题、提交 _type、是否显示 val）
const currentType = ref("static");
// 表单引用
const addRef = ref(null);
// 表单数据（必须有，模板 :model="addForm" 依赖它）
const addForm = reactive({
  id: null, // 有 id 表示编辑，无表示新增
  name: "",
  val: "", // 动态属性用
  _type: "static",
  cid: null,
});
// 校验规则
const addRules = reactive({
  name: [{ required: true, message: "请输入属性名", trigger: "blur" }],
});

onMounted(() => {
  get_category();
});

const get_category = () => {
  api.get_category(3).then((res) => {
    if (res.data.status === 200) {
      options.data = res.data.data;
    }
  });
};

// 切换 tab：只有已选三级分类、且该类型数据还没加载时才请求
const handleClick = (tab, event) => {
  if (options.selectID && options.selectID.length === 3) {
    const selectKey = options.selectID[2];
    const _type = tab.props.name;

    // 已加载过就不重复请求
    if (_type === "static" && !flag.static) return;
    if (_type === "dynamic" && !flag.dynamic) return;

    get_attr(selectKey, _type);
  }
};

// 选分类：重置两个 flag，重新加载当前 tab 类型
const changeSelect = (value) => {
  if (value && value.length === 3) {
    const selectKey = value[2];
    const _type = activeName.value;

    // 换了分类，之前的缓存都失效，允许重新获取
    flag.static = true;
    flag.dynamic = true;

    // 加载当前 tab 类型的属性
    get_attr(selectKey, _type);
  } else {
    // 没选三级分类（清空/选了一二级）→ 清空属性表格
    attrData.static = [];
    attrData.dynamic = [];
  }
};

// 加载属性
const get_attr = (s_key, s_type) => {
  console.log(s_key, s_type);

  if (s_type === "static") {
    api.get_attr_by_category(s_key, s_type).then((res) => {
      if (res.data.status === 200) {
        attrData.static = res.data.data;
        flag.static = false; // 静态已加载
      }
    });
  } else if (s_type === "dynamic") {
    api.get_attr_by_category(s_key, s_type).then((res) => {
      if (res.data.status === 200) {
        attrData.dynamic = res.data.data;
        flag.dynamic = false; // 动态已加载
      }
    });
  }
};
const addDialogClose = () => {
  addRef.value.resetFields();
  addDialogVisible.value = false;
};

// 打开弹窗：type = 'static' | 'dynamic'；传了 row 就是编辑
const openDialog = (type, row = null) => {
  currentType.value = type;
  addForm._type = type;

  if (row) {
    dialogTitle.value = type === "static" ? "修改静态属性" : "修改动态属性";
    addForm.id = row.id;
    addForm.name = row.name;
    addForm.val = (row.val || []).join(",");
  } else {
    dialogTitle.value = type === "static" ? "添加静态属性" : "添加动态属性";
    addForm.id = null;
    addForm.name = "";
    addForm.val = "";
  }

  addDialogVisible.value = true;
};

// 提交：有 id 就改，没 id 就新增
const submitAttr = () => {
  addRef.value.validate((valid) => {
    if (!valid) return;

    const cid = options.selectID[options.selectID.length - 1];
    const params = { name: addForm.name, _type: currentType.value, cid };
    if (currentType.value === "dynamic") params.val = addForm.val;

    // 三元表达式选接口：改 = PUT，增 = POST
    const req = addForm.id
      ? api.update_attr_value(addForm.id, params)
      : api.add_attribute(params);

    req
      .then((res) => {
        if (res.data.status === 200) {
          ElMessage({ type: "success", message: res.data.msg || "保存成功" });
          addDialogClose();
          get_attr(cid, currentType.value);
          flag[currentType.value] = false;
        } else {
          ElMessage({ type: "error", message: res.data.msg || "保存失败" });
        }
      })
      .catch(() => ElMessage({ type: "error", message: "请求失败" }));
  });
};

// 当前在哪个 tab 就按哪个类型编辑（静态 tab 时 activeName='static'，动态时='dynamic'）
const editAttr = (row) => openDialog(activeName.value, row);

// 删除属性：静态 / 动态通用
const delAttr = (row) => {
  ElMessageBox.confirm(`确实要删除属性「${row.name}」吗？`, "提示", {
    confirmButtonText: "确认",
    cancelButtonText: "取消",
    type: "warning",
  })
    .then(async () => {
      const res = await api.del_attribute(row.id);
      if (res.data.status === 200) {
        ElMessage({ type: "success", message: "删除成功" });
        const cid = options.selectID[options.selectID.length - 1];
        get_attr(cid, activeName.value);
      } else {
        ElMessage({ type: "error", message: res.data.msg || "删除失败" });
      }
    })
    .catch(() => {});
};

// 选择分类后触发（后续用来加载该分类的属性）
const handleCateChange = (val) => {
  console.log("选中的分类路径:", val);
  // 取最后一级 id 作为分类 id
  // const cid = val ? val[val.length - 1] : null
  // 后续调用 api.get_attributes(cid, 'static') 等
};

// 追加标签值并保存
const getTagValue = (val) => {
  const newVal = (val.inputValue || "").trim();
  if (!newVal) return; // 空值不提交

  // 将新输入值加到原来的数组中
  val.row.val.push(newVal);

  // 封装接口所需数据
  const params = {
    _type: activeName.value,
    val: val.row.val.join(","),
  };

  // 调用接口
  api
    .update_attr_value(val.row.id, params)
    .then((res) => {
      if (res.data.status === 200) {
        ElMessage({
          type: "success",
          message: res.data.msg || "添加成功",
        });
      } else {
        ElMessage({
          type: "error",
          message: res.data.msg || "添加失败",
        });
      }
    })
    .catch((err) => {
      console.error("添加属性值失败:", err);
    });
};

// 删除某个标签值并保存
const closeTag = (id, tagList, i) => {
  // 在列表中删除指定索引的数据
  tagList.splice(i, 1);

  // 封装接口所需数据
  const params = {
    val: tagList.join(","),
  };

  // 调用接口
  api
    .update_attr_value(id, params)
    .then((res) => {
      if (res.data.status === 200) {
        ElMessage({
          type: "success",
          message: res.data.msg || "删除成功",
        });
      } else {
        ElMessage({
          type: "error",
          message: res.data.msg || "删除失败",
        });
      }
    })
    .catch((err) => {
      console.error("删除属性值失败:", err);
    });
};
</script>

<style scoped>
.box-card {
  margin-top: 20px;
}
.attr_title {
  margin-right: 10px;
}
</style>
