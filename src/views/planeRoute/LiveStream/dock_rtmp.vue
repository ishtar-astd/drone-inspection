<template>
    <div ref="videoContainer" class="video-container"></div>
    <div ref="videoSubContainer" class="video-subContainer"></div>
  </template>
  
  <script setup>
  import { ref, onMounted } from 'vue';
  import flvjs from 'flv.js';
  import { ipConfig } from '@/types/ip_sn';
  
  const videoContainer = ref(null);
  const videoSubContainer = ref(null);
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
  </script>
  
  <style scoped>
  .video-container {
    text-align: left;
    width: 100%;
    height: 100%;
    border-radius: 8px;
    cursor: move;
    z-index: 6;
    margin: 0px;
  }
  .video-subContainer{
    text-align: left;
    right: 0px;
    bottom: 0px;
    width: 30%;
    height: 30%;
    border-radius: 8px;
    cursor: move;
    z-index: 7;
    margin: 0px;
  }
  </style>