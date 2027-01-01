<template>
    <div class="side-drawer" :class="{ 'open': isOpen }">
        <div class="drawer-content">
        <div ref="videoContainer" class="video-container"></div>
    </div>
  </div>
</template>
<script setup>
  import { ref, onMounted } from 'vue';
  import flvjs from 'flv.js';
  import { ipConfig } from '@/types/ip_sn';
  
  const videoContainer = ref(null);
  const URL = `http://${ipConfig.ip}:8080/live/1.flv`
  onMounted(() => {
    if (flvjs.isSupported()) {
      const videoElement = document.createElement('video');
      videoElement.controls = true;
      videoContainer.value.appendChild(videoElement);
  
      const flvPlayer = flvjs.createPlayer({
        type: 'flv',
        url: URL,
        isLive: true,
      },{
        enableStashBuffer:false,
      });
  
      flvPlayer.attachMediaElement(videoElement);
      flvPlayer.load();
      flvPlayer.play();
    }
  });

// 控制侧拉栏的显示状态
const isOpen = ref(false);

// 打开侧拉栏的方法
const openDrawer = () => {
  isOpen.value = !isOpen.value;
};

// 导出方法，方便父组件调用
defineExpose({
  openDrawer,
});
</script>
<style scoped>
.side-drawer { 
  position: fixed;
  top: 650px;
  left: 0px; 
  width: 180px; 
  height: 150px;
  background-color: #34495e;
  transition: left 1s ease,clip-path 1s ease;
  z-index: 0;
  clip-path: inset(0 0 0 180px);
}
.side-drawer.open {
  left: 200px; 
  width: 220px;
  z-index: 60;
  clip-path: inset(0 0 0 0);
  transition: left 1s ease, clip-path 1s ease;
}

.drawer-content {
  color: white;
  left: 180px;
}

.video-container {
text-align: left;
width: 100%;
height: 100%;
border-radius: 8px;
cursor: move;
z-index: 6;
margin: 0px;
}
</style>