<script setup lang="ts">
import { ref } from 'vue';
import { Md5 } from 'ts-md5';

// 表单数据模型
const dataForm = ref({
  username: '', // 用户名字段
  password: ''  // 密码字段
});

// 模拟API调用
const useAccountScriptSubmitApi = (formData:Object) => {
  return new Promise((resolve, reject) => {
    setTimeout(() => {
      // 模拟API请求成功
      console.log('模拟提交数据：', formData);
      resolve('模拟API请求成功');
    }, 1000); // 模拟请求延迟1秒
  });
};

// 表单提交
const submitHandle = () => {
  // 这里假设有一个简单的验证逻辑，实际项目中可能需要更复杂的验证
  if (!dataForm.value.username || !dataForm.value.password) {
    alert('用户名和密码不能为空');
    return;
  }
  
  // 定义MD5对象
  const md5 = new Md5();
  md5.appendAsciiStr(dataForm.value.password);
  dataForm.value.password = md5.end();
  console.log('加密密码：', dataForm.value.password);
  
  useAccountScriptSubmitApi(dataForm.value).then(() => {
    alert('操作成功');
    // 这里可以添加更多的操作，比如重置表单、关闭模态框等
    dataForm.value = { username: '', password: '' }; // 重置表单
  }).catch(error => {
    alert('操作失败');
    console.error(error);
  });
};
</script>

<template>
  <div>
    <!-- 用户名输入框 -->
    <input type="text" v-model="dataForm.username" placeholder="请输入用户名">
    <!-- 密码输入框 -->
    <input type="password" v-model="dataForm.password" placeholder="请输入密码">
    <!-- 提交按钮 -->
    <button @click="submitHandle">提交</button>
  </div>
</template>

<style scoped>
/* 这里可以添加一些CSS样式 */
div {
  margin: 20px;
}
input {
  margin-bottom: 10px;
}
button {
  padding: 5px 15px;
}
</style>