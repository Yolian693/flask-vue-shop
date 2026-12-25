import { createApp } from "vue";
import App from "./App.vue";
import ElementPlus from "element-plus";
import "element-plus/dist/index.css";
import iconPlugin from "./plugins/icons";
import echartsPlugin from "./plugins/echarts.js";
import router from "./router/index.js";

const app = createApp(App);

app.use(ElementPlus);
app.use(iconPlugin);
app.use(echartsPlugin); // 必须在 mount 之前；名字要和 import 一致
app.use(router); // 不装 router，<router-view> 永远是空的

app.mount("#app");
