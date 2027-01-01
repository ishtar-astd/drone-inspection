<template>
    <!-- 按钮用于触发文件夹选择 -->
    <el-button type="primary" @click="promptFolderSelection">选择文件夹</el-button>
    <!-- 隐藏的文件输入元素，用于选择文件夹 -->
    <input type="file" ref="folderInput" id="fileImage" name="fileImage" webkitdirectory style="display: none"
      @change="handleFolderSelect" />
  </template>
  <script setup>
  import { ref, onMounted } from 'vue';
  import { ElButton } from 'element-plus';
  
  // 定义响应式变量来存储文件列表和选择的文件夹路径
  const files = ref([]);
  const selectedFolderPath = ref('');
  
  // ref引用，用于操作<input>元素
  const folderInput = ref(null);
  // 在组件挂载后检查folderInput是否正确引用
  onMounted(() => {
    if (!folderInput.value) {
      console.error('folderInput 未正确引用');
    }
  });
  
  // 触发文件夹选择的方法
  const promptFolderSelection = () => {
    if (folderInput.value) {
      folderInput.value.click(); // 触发<input>的点击事件，打开文件夹选择对话框
    } else {
      console.error('folderInput 未正确引用');
    }
  };
  
  // 处理文件夹选择事件的方法
  const handleFolderSelect = event => {
    const selectedFiles = Array.from(event.target.files); // 获取选择的文件列表
    selectedFolderPath.value  = getRootPath(selectedFiles); // 获取文件夹的根路径
    console.log("选择的文件夹路径：", selectedFolderPath.value); // 控制台打印路径
  };
  
  // 获取文件夹根路径的方法
  const getRootPath = (files) => {
    if (files.length === 0) {
      return ''; // 如果没有选择文件，返回空字符串
    }
    // 获取第一个文件的绝对路径
    const firstFile = files[0];
  
    const firstFileRelativePath = firstFile.webkitRelativePath;
  
    return "C:/Users/86136/Desktop/waylines/"+firstFileRelativePath;
  };
  </script>