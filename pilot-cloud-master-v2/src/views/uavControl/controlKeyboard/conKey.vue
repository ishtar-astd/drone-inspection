<template>
    <div class="virtualKeyboard">
      <div class="row">
        <button class="key" @click="sendKeys('q')">
          Q
          <span>左转</span>
        </button>
        <button class="key" @click="sendKeys('w')">
          W
          <span>前进</span>
        </button>
        <button class="key" @click="sendKeys('e')">
          E
          <span>右转</span>
        </button>
      </div>
      <div class="row">
        <button class="key" @click="sendKeys('a')">
          A
          <span>左移</span>
        </button>
        <button class="key" @click="sendKeys('s')">
          S
          <span>后退</span>
        </button>
        <button class="key" @click="sendKeys('d')">
          D
          <span>右移</span>
        </button>
      </div>
      <div class="row">
        <button class="key long-key" @click="sendKeys('z')">
          Z
          <span>一键起飞</span>
          <span></span>
        </button>
        <button class="key long-key" @click="sendKeys('b')">
          B
          <span>原地降落</span>
        </button>
      </div>
      <div class="camera">
        <div class="row camera-controls">
        <button class="key" @click="sendCameraKey('ArrowUp')">
          <el-icon><CaretTop /></el-icon>
          <span>相机上</span>
        </button>
        <button class="key" @click="sendCameraKey('ArrowDown')">
          <el-icon><CaretBottom /></el-icon>
          <span>相机下</span>
        </button>
        <button class="key" @click="sendCameraKey('ArrowLeft')">
          <el-icon><CaretLeft /></el-icon>
          <span>相机左</span>
        </button>
        <button class="key" @click="sendCameraKey('ArrowRight')">
          <el-icon><CaretRight /></el-icon>
          <span>相机右</span>
        </button>
      </div>
      </div>
    </div>
  </template>
  
  <script setup>
  import { defineEmits, onMounted, onUnmounted } from 'vue';
  import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus';
  
  // defineEmits是一个用于定义组件可以触发的自定义事件的函数
  const emits = defineEmits(['sendKey', 'sendCameraKey']);
  
  const sendKeys = (key) => {
    switch(key){
      case 'q':
      ElMessage.success('左转10°');

        break;
      case 'w':
      ElMessage.success('前进1米');

        break;
      case 'e':
      ElMessage.success('右转10°');

        break;
      case 'a':
      ElMessage.success('左移1米');

        break;
      case 's':
      ElMessage.success('后退1米');

        break;
      case 'd':
      ElMessage.success('右移1米');

        break;
      case 'z':
      ElMessage.success('一键起飞成功');

        break;
      case 'b':
      ElMessage.success('原地降落成功，可选择是否返航或悬停');

        break;
    }
    emits('sendKey', key);
  };
  
  const sendCameraKey = (key) => {
    switch(key){
      case 'ArrowUp':
      ElMessage.success('相机上3弧度');

        break;
      case 'ArrowDown':
      ElMessage.success('相机下3弧度');

        break;
      case 'ArrowLeft':
      ElMessage.success('相机左3弧度');

        break;
      case 'ArrowRight':
      ElMessage.success('相机右3弧度');

        break;
    }
    emits('sendCameraKey', key);
  };
  // 定义一个处理键盘事件的函数
const handleKeyPress = (event) => {
  switch (event.key) {
    case 'Q':
    case 'q':
      ElMessage.success('左转10°');
      emits('sendKey', 'q');
      break;
    case 'W':
    case 'w':
      ElMessage.success('前进1米');
      emits('sendKey', 'w');
      break;
    case 'E':
    case 'e':
      ElMessage.success('右转10°');
      emits('sendKey', 'e');
      break;
    case 'A':
    case 'a':
      ElMessage.success('左移1米');
      emits('sendKey', 'a');
      break;
    case 'S':
    case 's':
      ElMessage.success('后退1米');
      emits('sendKey', 's');
      break;
    case 'D':
    case 'd':
      ElMessage.success('右移1米');
      emits('sendKey', 'd');
      break;
    case 'Z':
    case 'z':
      ElMessage.success('一键起飞成功');
      emits('sendKey', 'z');
      break;
    case 'B':
    case 'b':
      ElMessage.success('原地降落成功，可选择是否返航或悬停');
      emits('sendKey', 'b');
      break;
    // 添加对方向键的监听
    case 'ArrowUp':
      ElMessage.success('相机上3弧度');
      emits('sendCameraKey', 'ArrowUp');
      break;
    case 'ArrowDown':
      ElMessage.success('相机下3弧度');
      emits('sendCameraKey', 'ArrowDown');
      break;
    case 'ArrowLeft':
      ElMessage.success('相机左3弧度');
      emits('sendCameraKey', 'ArrowLeft');
      break;
    case 'ArrowRight':
      ElMessage.success('相机右3弧度');
      emits('sendCameraKey', 'ArrowRight');
      break;
  }
};
// 在组件挂载时添加键盘事件监听器
onMounted(() => {
  window.addEventListener('keydown', handleKeyPress);
});

// 在组件卸载时移除监听器
onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyPress);
});
  </script>
  
  <style scoped>
  .virtualKeyboard {
    /* position: relative; */
    display: flex;
    flex-direction: column;
    align-items: center;
    top:375px;
    width:420px;
    padding: 20px;
    /* border: 1px solid #ccc;
    border-radius: 10px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    background-color: #f9f9f9;
    opacity: 0.8; */
    /* z-index: 999; */
    justify-content: center;
  }
  .row {
    display: flex;
    justify-content: center;
    margin-bottom: 10px;
  }
  
  .key {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    margin: 0 5px;
    padding: 8px 13px;
    font-size: 14px;
    border: 1px solid #ddd;
    border-radius: 5px;
    background-color: #fff;
    transition: background-color 0.3s;
  }
  
  .key:hover {
    background-color: #f0f0f0;
  }
  
  .long-key {
    width: 80px;
  }
  
  .camera-controls .key {
    padding: 20px 15px;
    font-size: 16px;
  }
  
  .key span {
    margin-top: 5px;
    font-size: 12px;
    color: #666;
  }
  </style>