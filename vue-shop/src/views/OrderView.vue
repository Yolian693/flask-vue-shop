<template>
  <el-breadcrumb :separator-icon="ArrowRight">
    <el-breadcrumb-item :to="{ path: '/' }">Home</el-breadcrumb-item>
    <el-breadcrumb-item>订单管理</el-breadcrumb-item>
    <el-breadcrumb-item>订单列表</el-breadcrumb-item>
  </el-breadcrumb>

  <el-card class="box-card">
    <el-row>
      <el-col :span="8">
        <el-input
          v-model="searchName"
          placeholder="请输入要搜索的订单"
          clearable
        >
          <template #append>
            <el-button :icon="Search" @click="searchOrder" />
          </template>
        </el-input>
      </el-col>
    </el-row>

    <el-row>
      <el-table :data="orderTable.data" border>
        <el-table-column type="index" width="50" />
        <el-table-column label="订单号" prop="id" width="90" />
        <el-table-column label="订单用户" prop="user" width="150" />
        <el-table-column label="订单价格" prop="price" width="150" />
        <el-table-column label="订单数量" prop="number" width="150" />
        <el-table-column label="是否支付" prop="pay_status" width="150">
          <template #default="scope">
            <el-tag v-if="scope.row.pay_status === 1" type="success"
              >已支付</el-tag
            >
            <el-tag v-else type="info">未支付</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="是否发货" prop="is_send" width="150">
          <template #default="scope">
            <el-tag v-if="scope.row.is_send === 1" type="success"
              >已发货</el-tag
            >
            <el-tag v-else type="info">未发货</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="340">
          <template #default="scope">
            <el-button
              v-if="scope.row.is_send !== 1"
              type="success"
              :icon="Van"
              size="small"
              @click="sendOrder(scope.row)"
              >发货</el-button
            >
            <el-button v-else type="info" size="small" disabled
              >已发货</el-button
            >
            <el-button
              type="primary"
              :icon="Document"
              size="small"
              @click="showDetail(scope.row.id)"
              >详情</el-button
            >
            <el-button
              type="warning"
              :icon="Promotion"
              size="small"
              @click="showExpress(scope.row.id)"
              >查看物流</el-button
            >
          </template>
        </el-table-column>
      </el-table>
    </el-row>
  </el-card>
  <el-dialog v-model="expressVisible" title="物流信息" width="45%">
    <el-empty v-if="!expressList.length" description="暂无物流信息" />
    <el-timeline v-else>
      <el-timeline-item
        v-for="e in expressList"
        :key="e.id"
        :timestamp="e.update_time"
        placement="top"
      >
        {{ e.content }}
      </el-timeline-item>
    </el-timeline>
  </el-dialog>
  <el-dialog v-model="detailVisible" title="订单详情" width="62%">
    <el-descriptions :column="3" border>
      <el-descriptions-item label="订单号">{{
        detail.id
      }}</el-descriptions-item>
      <el-descriptions-item label="下单用户">{{
        detail.user || "—"
      }}</el-descriptions-item>
      <el-descriptions-item label="订单金额"
        >￥{{ detail.price }}</el-descriptions-item
      >
      <el-descriptions-item label="商品件数">{{
        detail.number
      }}</el-descriptions-item>
      <el-descriptions-item label="支付状态">
        <el-tag :type="detail.pay_status === 1 ? 'success' : 'info'">
          {{ detail.pay_status === 1 ? "已支付" : "未支付" }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="发货状态">
        <el-tag :type="detail.is_send === 1 ? 'success' : 'info'">
          {{ detail.is_send === 1 ? "已发货" : "未发货" }}
        </el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="收货地址" :span="3">
        {{ detail.address || "—" }}
      </el-descriptions-item>
      <el-descriptions-item label="发票抬头">
        {{ detail.fapiao_title || "—" }}
      </el-descriptions-item>
      <el-descriptions-item label="发票内容" :span="2">
        {{ detail.fapiao_content || "—" }}
      </el-descriptions-item>
    </el-descriptions>

    <el-divider content-position="left">商品明细</el-divider>
    <el-empty
      v-if="!detail.order_detail || !detail.order_detail.length"
      description="暂无商品明细"
      :image-size="60"
    />
    <el-table v-else :data="detail.order_detail" border size="small">
      <el-table-column type="index" width="50" />
      <el-table-column label="图片" width="80" align="center">
        <template #default="scope">
          <el-image
            v-if="scope.row.pic"
            :src="imgUrl(scope.row.pic)"
            fit="cover"
            style="width: 48px; height: 48px; border-radius: 4px"
          />
          <span v-else>—</span>
        </template>
      </el-table-column>
      <el-table-column label="商品名称" prop="pname" show-overflow-tooltip />
      <el-table-column label="单价" prop="price" width="100" align="center" />
      <el-table-column label="数量" prop="number" width="80" align="center" />
      <el-table-column
        label="小计"
        prop="total_price"
        width="110"
        align="center"
      />
    </el-table>

    <el-divider content-position="left">物流信息</el-divider>
    <el-empty
      v-if="!detail.express || !detail.express.length"
      description="暂无物流信息"
      :image-size="60"
    />
    <el-timeline v-else>
      <el-timeline-item
        v-for="e in detail.express"
        :key="e.id"
        :timestamp="e.update_time"
        placement="top"
      >
        {{ e.content }}
      </el-timeline-item>
    </el-timeline>
  </el-dialog>
</template>

<script setup>
import {
  ArrowRight,
  Document,
  Promotion,
  Search,
  Van,
} from "@element-plus/icons-vue";
import { onMounted, reactive, ref } from "vue";
import api from "@/api/index.js";
import base from "@/api/base.js";

const searchName = ref("");

const orderTable = reactive({
  data: [],
});

onMounted(() => {
  getOrderList();
});

const getOrderList = (name) => {
  api.get_order_list({ name }).then((res) => {
    if (res.data.status === 200) {
      orderTable.data = res.data.data;
    }
  });
};

const searchOrder = () => {
  getOrderList(searchName.value);
};

// 物流弹窗
const expressVisible = ref(false);
const expressList = ref([]);

const showExpress = (id) => {
  api.get_express(id).then((res) => {
    if (res.data.status === 200) {
      expressList.value = res.data.data;
      expressVisible.value = true;
    } else {
      ElMessage({ type: "error", message: res.data.msg || "获取物流失败" });
    }
  });
};

// 订单详情弹窗
const detailVisible = ref(false);
const detail = ref({});

// 后端存的是 /static/upload/xxx.png，要拼上服务器地址才是完整 URL
const imgUrl = (pic) => {
  if (!pic) return "";
  if (pic.startsWith("http")) return pic;
  return base.baseUrl + pic;
};

const showDetail = (id) => {
  api.get_order(id).then((res) => {
    if (res.data.status === 200) {
      detail.value = res.data.data;
      detailVisible.value = true;
    } else {
      ElMessage({ type: "error", message: res.data.msg || "获取订单详情失败" });
    }
  });
};

const sendOrder = (row) => {
  ElMessageBox.confirm(`确认给订单 ${row.id} 发货吗？`, "发货确认", {
    type: "warning",
    confirmButtonText: "确认发货",
    cancelButtonText: "取消",
  })
    .then(() => api.update_order(row.id, { is_send: 1 }))
    .then((res) => {
      if (res.data.status === 200) {
        ElMessage({ type: "success", message: "发货成功" });
        getOrderList(searchName.value);
      } else {
        ElMessage({ type: "error", message: res.data.msg || "发货失败" });
      }
    })
    .catch((err) => {
      // 点"取消"或关弹窗不算错误，别弹红框
      if (err === "cancel" || err === "close") return;
      ElMessage({ type: "error", message: "发货请求失败" });
    });
};
</script>

<style scoped>
.box-card {
  margin-top: 20px;
}
</style>
