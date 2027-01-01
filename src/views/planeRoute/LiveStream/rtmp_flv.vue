<template>
  <div class="video-container">
    <img v-if="frame" :src="frame" alt="违章建筑识别画面" />
    <span v-else role="status" style="color: #ddd;">{{ message }}</span>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref } from 'vue';
import { detectionWsUrl } from '@/store/buildingInspection';

const frame = ref('');
const message = ref(detectionWsUrl ? '正在连接建筑识别服务…' : '建筑识别服务未配置');
let socket;
let retry;

function connect() {
  try {
    socket = new WebSocket(detectionWsUrl);
    socket.binaryType = 'blob';
    socket.onopen = () => {
      message.value = '等待建筑识别画面…';
      socket.send('start');
    };
    socket.onmessage = event => {
      if (!(event.data instanceof Blob)) return;
      if (frame.value) URL.revokeObjectURL(frame.value);
      frame.value = URL.createObjectURL(event.data);
    };
    socket.onclose = () => {
      if (frame.value) URL.revokeObjectURL(frame.value);
      frame.value = '';
      message.value = '建筑识别服务暂未连接，正在重试…';
      retry = window.setTimeout(connect, 3000);
    };
  } catch {
    message.value = '建筑识别服务地址无效';
  }
}

onMounted(() => { if (detectionWsUrl) connect(); });
onBeforeUnmount(() => {
  window.clearTimeout(retry);
  if (socket) {
    socket.onclose = null;
    socket.close();
  }
  if (frame.value) URL.revokeObjectURL(frame.value);
});
</script>


<style scoped>
.video-container {
  overflow: hidden;
  width: 100%;
  height: 100%;
  border-radius: 8px;
  background-color: #000;
  position: relative;
  margin: 0px;
  display: flex;
  align-items: center;
  justify-content: center;
}
.video-container img {
  width: 100%;
  height: 100%;
  object-fit: contain;
}
</style>