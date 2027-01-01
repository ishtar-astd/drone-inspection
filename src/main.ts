
import "./polyfills"
import { createApp } from 'vue'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import {setDefaultOptions} from 'esri-loader'
import AMapLoader from '@amap/amap-jsapi-loader';
// VideoPlayer视频播放器
import videoPlayer from 'vue-video-player'
import 'video.js/dist/video-js.css'
import 'videojs-flash'
// video.js
import Video from 'video.js'
//引入模板scss
import '@/styles/index.scss'
import '@/styles/stylesDJI/index.scss'
import '@/styles/command.scss'
import '@/styles/themes.scss'
import '@/styles/mission.scss'
import '@/styles/theme'
//svg插件需要配置代码
import 'virtual:svg-icons-register'
//引入自定义插件对象：注册整个项目的全局组件
import gloalComponent from '@/components';
//引入路由
import router from '@/router/index';
//引入仓库
import {createPinia } from 'pinia';
//引入路由鉴权文件
// import './permisstion'
// 引入axios
import axios from 'axios'
// 引入mitt
import mitt from 'mitt'
// 引入ant-design-vue
import * as Icons from '@ant-design/icons-vue'
// 引入antd
import Antd from 'ant-design-vue'
import App from '@/App.vue'
import DataVVue3 from '@kjgl77/datav-vue3';
// vuex仓库
import store,{ storeKey } from '@/store/index'
// import { createInstance } from './root'
// import { useDirectives } from  '@/directives/directives'
// 创建应用实例
setDefaultOptions({
  css: true,
  version: '4.28',
})
const app = createApp(App)
// const app = createInstance(App)
//引入全局配置
app.config.globalProperties.$axios = axios// 挂载axios到全局
app.config.globalProperties.$mitt = mitt();// 挂载mitt到全局
const pinia = createPinia();

//安装自定义插件
app.use(gloalComponent);
app.use(store,storeKey)
//注册路由模版
app.use(router)
app.use(pinia)
app.use(ElementPlus)
app.use(videoPlayer)
app.use(Antd)
app.use(DataVVue3);
app.mount('#app')
// 全局使用图标，遍历引入
const icons: any = Icons
for (const i in icons) {
  app.component(i, icons[i])
}
import * as buffer from "buffer"; //引入buffer
 
if (typeof (window as any).Buffer === "undefined") { // 判断当前环境是否有Buffer对象
   (window as any).Buffer = buffer.Buffer; // Buffer对象不存在则创建导入的buffer
}

// // 异步加载高德地图SDK
// AMapLoader.load({
//   version: '2.0', // 请根据需要指定版本号
//   plugins: ['AMap.MouseTool'], // 请根据需要指定插件
// }).then((AMap:any) => {
//    // 初始化地图实例
//    const map = new AMap.Map('mapContainer', {
//     zoom: 10,
//     center: [116.39, 39.9] // 北京市中心点
//   });
//   // 初始化鼠标工具
//   const mouseTool = new AMap.MouseTool(map);

//   // 将地图实例和鼠标工具添加到全局属性
//   app.config.globalProperties.$aMap = AMap;
//   app.config.globalProperties.$map = map;
//   app.config.globalProperties.$mouseTool = mouseTool;

//   // 挂载Vue应用实例
//   app.mount('#app');
// }).catch((err:string) => {
//   console.error('高德地图SDK加载失败:', err);
// });
