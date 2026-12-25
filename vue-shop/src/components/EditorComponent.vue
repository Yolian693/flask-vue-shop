<template>
  <editor v-model="textContent" :init="init" />
</template>

<script setup>
import tinymce from "tinymce/tinymce";
import Editor from "@tinymce/tinymce-vue";

// 主题、图标、模型
import "tinymce/themes/silver/theme";
import "tinymce/icons/default";
import "tinymce/models/dom";

// 插件
import "tinymce/plugins/image";
import "tinymce/plugins/importcss";
import "tinymce/plugins/media";
import "tinymce/plugins/table";
import "tinymce/plugins/lists";
import "tinymce/plugins/charmap";
import "tinymce/plugins/wordcount";
import "tinymce/plugins/codesample";
import "tinymce/plugins/code";
import "tinymce/plugins/fullscreen";
import "tinymce/plugins/link";
import "tinymce/plugins/preview";
import "tinymce/plugins/template";
import "tinymce/plugins/save";
import "tinymce/plugins/searchreplace";
import "tinymce/plugins/pagebreak";
import "tinymce/plugins/insertdatetime";

import { reactive, ref, watch, onMounted } from "vue";

const emit = defineEmits(["onDataEvent"]);

const props = defineProps({
  value: {
    type: String,
    default: "",
  },
  plugins: {
    type: [String, Array],
    default: "lists image media table wordcount save preview",
  },
  toolbar: {
    type: [String, Array],
    default:
      "undo redo | formatselect | bold italic underline strikethrough forecolor backcolor | alignleft aligncenter alignright alignjustify | bullist numlist outdent indent blockquote | lists image media table | codesample code removeformat save preview",
  },
});

const init = reactive({
  width: 720,
  height: 300,
  language_url: "/tinymce/langs/zh-Hans.js",
  language: "zh-Hans",
  skin_url: "/tinymce/skins/ui/oxide",
  plugins: props.plugins,
  toolbar: props.toolbar,
  content_css: "/tinymce/skins/content/default/content.css",
  branding: false,
  menubar: false,
  statusbar: true,
  init_instance_callback: (editor) => {
    console.log("初始化完成：", editor);
  },
  // TinyMCE 6 图片上传处理：blobInfo, progress（返回 Promise）
  images_upload_handler: (blobInfo, progress) =>
    new Promise((resolve, reject) => {
      const img = "data:image/jpeg;base64," + blobInfo.base64();
      console.log("图片上传处理：", img);
      resolve(img);
    }),
});

const textContent = ref(props.value);

watch(
  () => props.value,
  (newValue) => {
    textContent.value = newValue;
  },
);

watch(textContent, (newValue) => {
  emit("onDataEvent", newValue);
});

onMounted(() => {
  tinymce.init({});
});
</script>
