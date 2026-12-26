// 导入 Vue 框架的核心功能
import { createApp, ComponentCustomProperties, App as VueApp } from 'vue'

// 声明模块，用于扩展 Vue 组件的全局属性
declare module '@vue/runtime-core' {
  // 扩展 ComponentCustomProperties 接口，添加自定义的全局属性
  interface ComponentCustomProperties {
    // $aMap: 用于访问地图服务的类或对象
    $aMap: any // Map类
    // $map: 用于存储地图实例的变量
    $map: any // 地图对象
    // $mouseTool: 用于地图上的鼠标工具，如绘制工具等
    $mouseTool: any
  }
}

// 定义一个变量来存储全局属性，类型为 ComponentCustomProperties
let root: ComponentCustomProperties

// 定义一个变量来存储 Vue 应用实例，初始值为 null
let app = null as any

// 创建 Vue 应用实例的函数
export function createInstance (App: any): VueApp {
  // 使用 createApp 创建 Vue 应用实例
  app = createApp(App)
  // 配置全局属性，将 app.config.globalProperties 转换为 ComponentCustomProperties 类型，并赋值给 root
  root = app.config.globalProperties as ComponentCustomProperties
  // 返回创建的 Vue 应用实例
  return app
}

// 获取全局属性的函数
export function getRoot (): ComponentCustomProperties {
  // 返回全局属性对象 root
  return root
}

// 获取 Vue 应用实例的函数
export function getApp (): VueApp {
  // 返回 Vue 应用实例 app
  return app
}
