import axios from "axios";
import { showMessage } from "./status";
import { ElMessage } from "element-plus";
// 设置接口超时时间
axios.defaults.timeout = 20000;
// 创建axios实例
const http = axios.create({
  baseURL: "http://127.0.0.1:8004",
  // 请求超时时间
  timeout: 5000,
  // 返回数据类型
  responseType: 'json',
});

// axios请求拦截器
http.interceptors.request.use(config => {
  return config;
}, error => {
  return Promise.reject(error);
});

// axios响应拦截器
http.interceptors.response.use(response => {
  return response.data;
}, error => {
    const {response} = error;
    if (response) {
      // 请求已发出，但是不在2xx的范围
      showMessage(response.status);           // 传入响应码，匹配响应码对应信息
      return Promise.reject(response.data);
    } else {
      ElMessage.warning('网络连接异常,请稍后再试!');
    }
});

// 导出http实例
export default http;
  
 