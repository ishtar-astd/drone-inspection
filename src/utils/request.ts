//axios二次封装
import axios from "axios";
import { ElMessage } from "element-plus";
//引入用户相关的仓库
import useUserStore from '@/store/modules/user'

//一、利用axios对象的create方法，创建axios实例(其他配置：基础路径、超时时间)
const request = axios.create({
  baseURL: import.meta.env.VITE_APP_BASE_API,

  // baseURL:  "http://116.62.147.119:3636",
  timeout: 5000,//超时时间设置
});

//二、request实例添加请求与响应拦截器
request.interceptors.request.use((config) => {
    //获取用户相关的小仓库:获取仓库内部token,登录成功以后携带给服务器
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers.token = userStore.token
    }
    //config配置对象,headers属性请求头,经常给服务器端携带公共参数
    //返回配置对象
  return config;
});

//三、相应拦截器
request.interceptors.response.use((response) => {
  //成功回调
  //简化数据
  return response.data;
},
  (error) => {
    //处理网络错误
    //定义一个变量：存储网络错误信息
    //msg这里还可以message
    let message = "";
    const status = error.response.status;
    switch (status) {
      case 401:
        message = "TOKEN过期";
        break;
      case 403:
        message = "无权访问";
        break;
      case 404:
        message = "请求地址错误";
        break;
      case 500:
        message = "服务器出现问题";
        break;
      case "ECONNABORTED":
        message = "请求超时";
        break;
      default:
        message = "无网络";
        break;
    }
    //提示错误信息
    ElMessage({
      type: "error",
      message
    });
    return Promise.reject(error);

    // if (status === 404) {
    //   location.href = '/login'
    // }
    // return Promise.reject(error)
  }
)
//对外暴露
export default request
