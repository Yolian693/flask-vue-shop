<template>
  <el-breadcrumb :separator-icon="ArrowRight">
    <el-breadcrumb-item :to="{ path: '/' }">Home</el-breadcrumb-item>
    <el-breadcrumb-item>数据统计</el-breadcrumb-item>
    <el-breadcrumb-item>数据图表</el-breadcrumb-item>
  </el-breadcrumb>

  <div id="chart" class="chart"></div>

  <div class="charts">
    <div id="chart1"></div>
    <div id="chart2"></div>
    <div id="chart3"></div>
  </div>
</template>

<script setup>
import { ArrowRight } from "@element-plus/icons-vue";
import api from "@/api/index.js";
import { getCurrentInstance, nextTick, onMounted, onUnmounted } from "vue";

const { proxy } = getCurrentInstance();

// 大图：最高/最低温度折线
const optionBig = {
  title: { text: "Temperature Change in the Coming Week" },
  tooltip: { trigger: "axis" },
  legend: {},
  toolbox: {
    show: true,
    feature: {
      dataZoom: { yAxisIndex: "none" },
      dataView: { readOnly: false },
      magicType: { type: ["line", "bar"] },
      restore: {},
      saveAsImage: {},
    },
  },
  xAxis: {
    type: "category",
    boundaryGap: false,
    data: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
  },
  yAxis: {
    type: "value",
    axisLabel: { formatter: "{value} °C" },
  },
  series: [
    {
      name: "Highest",
      type: "line",
      data: [10, 11, 13, 11, 12, 12, 9],
      markPoint: {
        data: [
          { type: "max", name: "Max" },
          { type: "min", name: "Min" },
        ],
      },
      markLine: {
        data: [{ type: "average", name: "Avg" }],
      },
    },
    {
      name: "Lowest",
      type: "line",
      data: [1, -2, 2, 5, 3, 2, 0],
      markPoint: {
        data: [{ name: "周最低", value: -2, xAxis: 1, yAxis: -1.5 }],
      },
      markLine: {
        data: [{ type: "average", name: "Avg" }],
      },
    },
  ],
};

// 第 1 张小图：折线
const option1 = {
  xAxis: {
    type: "category",
    data: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
  },
  yAxis: { type: "value" },
  series: [
    {
      data: [150, 230, 224, 218, 135, 147, 260],
      type: "line",
    },
  ],
};

// 第 2 张小图：柱状
const option2 = {
  xAxis: {
    type: "category",
    data: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
  },
  yAxis: { type: "value" },
  series: [
    {
      data: [120, 200, 150, 80, 70, 110, 130],
      type: "bar",
    },
  ],
};

// 第 3 张小图：客户消费金额占比（玫瑰图，标签在内部）
const option3 = {
  title: {
    text: "客户消费占比",
    left: "center",
    top: 6,
    textStyle: { fontSize: 14, fontWeight: "normal", color: "#666" },
  },
  legend: { top: "bottom" },
  toolbox: {
    show: true,
    feature: {
      dataView: { show: true, readOnly: false },
      restore: { show: true },
      saveAsImage: { show: true },
    },
  },
  tooltip: { trigger: "item", formatter: "{b}：{c} 元（{d}%）" },
  // 重叠时自动隐藏（8 瓣以上才用得上，4 瓣基本不会触发，留着兜底）
  labelLayout: { hideOverlap: true },
  series: [
    {
      name: "消费金额",
      type: "pie",
      radius: ["16%", "66%"], // 花瓣放大，给文字腾地方
      center: ["50%", "52%"],
      roseType: "area",
      itemStyle: { borderRadius: 8 },
      label: {
        position: "inside",
        color: "#fff",
        fontSize: 13, // 初始值，后面会被动态字号覆盖
        lineHeight: 17,
        width: 62, // 限制文字宽度，超了才截断
        overflow: "truncate", // 放不下就省略，不再溢出花瓣
        formatter: "{b}", // ← 只显示名字，金额交给 tooltip
      },
      labelLine: { show: false },
      data: [],
    },
  ],
};

// 保存图表实例：用普通对象，不要 reactive（echarts 实例被 Proxy 包住会出问题）
const chartRefs = {};
// 按容器短边算字号：容器越高字越大，跟花瓣面积同比例增长
const fitChart3Label = () => {
  const dom = document.getElementById("chart3");
  if (!dom || !chartRefs.chart3) return;

  const shortSide = Math.min(dom.clientWidth, dom.clientHeight);
  // 400px 高的容器 → 400/32 ≈ 13px；缩到 300px → 9px
  const size = Math.max(9, Math.round(shortSide / 32));

  chartRefs.chart3.setOption({
    series: [{ label: { fontSize: size, lineHeight: size + 4 } }],
  });
};
// 窗口缩放时让所有图表跟着重算尺寸
const handleResize = () => {
  Object.values(chartRefs).forEach((c) => c && c.resize());
  fitChart3Label(); // 缩放后重新算字号
};

onMounted(() => {
  // 4 个容器全部渲染，chart2 先给默认数据占位
  chartRefs.chart = proxy.$echarts("chart", optionBig);
  chartRefs.chart1 = proxy.$echarts("chart1", option1);
  chartRefs.chart2 = proxy.$echarts("chart2", option2);
  chartRefs.chart3 = proxy.$echarts("chart3", option3);

  // 拉真实数据，覆盖 chart2
  getCateGroup();
  getOrderGroup();
  // 首次渲染后按当前容器算一次字号
  nextTick(() => fitChart3Label());

  window.addEventListener("resize", handleResize);
});

// 离开页面：摘监听 + 销毁实例，防止内存泄漏
onUnmounted(() => {
  window.removeEventListener("resize", handleResize);
  Object.values(chartRefs).forEach((c) => c && c.dispose());
});

// 获取分类分组数据，更新第 2 张小图
const getCateGroup = () => {
  api
    .get_category_group()
    .then((res) => {
      if (res.data.status === 200) {
        const { series, xAxis } = res.data.data;

        // 原地改 option2 的数据和横轴
        option2.series[0].data = series;
        option2.xAxis.data = xAxis;

        // 复用已初始化的实例，setOption 更新即可
        if (chartRefs.chart2) {
          chartRefs.chart2.setOption(option2);
        } else {
          chartRefs.chart2 = proxy.$echarts("chart2", option2);
        }
      } else {
        ElMessage({
          type: "warning",
          message: res.data.msg || "获取分类数据失败",
        });
      }
    })
    .catch((err) => {
      console.error("获取分类分组数据出错:", err);
    });
};
// 获取各用户消费占比，更新第 3 张小图
const getOrderGroup = () => {
  api
    .get_order_group()
    .then((res) => {
      if (res.data.status === 200) {
        option3.series[0].data = res.data.data;

        if (chartRefs.chart3) {
          chartRefs.chart3.setOption(option3);
        } else {
          chartRefs.chart3 = proxy.$echarts("chart3", option3);
        }
        // 数据变了，花瓣大小也变了，字号重算一次
        nextTick(() => fitChart3Label());
      } else {
        ElMessage({
          type: "warning",
          message: res.data.msg || "获取消费占比失败",
        });
      }
    })
    .catch((err) => {
      console.error("获取消费占比出错:", err);
    });
};
</script>

<style scoped>
.chart {
  width: 100%;
  height: 500px;
  margin-top: 20px;
  background-color: white;
}
.charts {
  display: flex;
}
.charts div {
  flex: 1;
  height: 400px;
  background-color: white;
  margin: 10px;
  padding: 10px;
}
</style>
