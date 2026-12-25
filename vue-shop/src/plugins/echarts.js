import * as echarts from "echarts";

export default {
  // echarts 作为全局变量使用
  install: (app) => {
    // 配置全局变量,element代表将图表渲染到哪个元素上;
    app.config.globalProperties.$echarts = (element, option) => {
      // 获取要渲染图表的 DOM 元素（支持传 id 字符串或 DOM 元素）
      const dom =
        typeof element === "string"
          ? document.getElementById(element)
          : element;

      if (!dom) {
        console.error("图表容器不存在:", element);
        return null;
      }

      // 初始化图表
      const myChart = echarts.init(dom);

      // 渲染图表（option 由调用方传入，或用默认配置）
      myChart.setOption(
        option || {
          title: { text: "示例图表" },
          tooltip: {},
          xAxis: { data: ["周一", "周二", "周三", "周四", "周五"] },
          yAxis: {},
          series: [
            {
              name: "数量",
              type: "bar",
              data: [5, 20, 36, 10, 15],
            },
          ],
        },
      );

      // 返回实例，方便后续更新/销毁/resize
      return myChart;
    };
  },
};
