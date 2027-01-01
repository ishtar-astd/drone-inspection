<template>
  <!-- <div class="video-container"> -->
          <video id="video" controls autoplay muted width="102%" height="102%"
          poster="../../../assets/images/大疆无人机.png"></video>
  <!-- </div> -->
</template>
<script setup>
import { ref, onMounted, onBeforeUnmount, onActivated, onDeactivated } from "vue";

const webRtcServer = ref();
// webrtc服务器地址
const IP = "http://127.0.0.1:8000";
onMounted(() => {
  initVideo();
});
onBeforeUnmount(() => {
  destroyVideo();
});
// 页面激活
onActivated(() => {
  // 缓存页面 打开页面 实现播放
  const video = document.getElementById("video");
  video.paused && video.play();
});

// 页面停用
onDeactivated(() => {
  // 缓存页面 离开页面 实现暂停
  const video = document.getElementById("video");
  video.play && video.pause();
});

// 创建视频实例
const initVideo = () => {
  webRtcServer.value = new WebRtcStreamer("video", IP);
  webRtcServer.value.connect(
    "rtsp://127.0.0.1:8556/live/stream"
  );
};
// 销毁视频实例
const destroyVideo = () => {
  webRtcServer.value &&
    (webRtcServer.value.disconnect(), (webRtcServer.value = null));
};
</script>
<style scoped>
.video-container {
  position: absolute;
  background-color: #293f54;
  /* max-height: 20%; */
  overflow-y: auto;
  text-align: left;
  /* width: 250px;
  height: 250px; */
  /* 241106尝试直播100%填充容器 */
  width: 100%;
  height: 100%;
  /* resize: none; */
  /* 禁止调整大小 */
  overflow: hidden;
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
  text-align: center;
  border-radius: 8px;
  cursor: move;
  color: white;
  z-index: 1000;
  /* 确保容器在页面上层 */
  margin: 0px;
}
</style>