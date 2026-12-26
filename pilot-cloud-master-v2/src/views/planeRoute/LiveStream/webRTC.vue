<template>
    <div class="webrtc-container">
      <video id="video" autoplay ref="videoElement" class="video-player"></video>
    </div>
  </template>
  
  <script setup>
  import { onMounted, ref } from 'vue';
  
  // 定义 ref
  const videoElement = ref(null);
  
  onMounted(() => {
    const peerConnection = new RTCPeerConnection({
      iceServers: [{ urls: 'stun:stun.l.google.com:19302' }] // 使用 Google 的 STUN 服务器
    });
  
    // 添加 ICE 候选
    peerConnection.onicecandidate = (event) => {
      if (event.candidate) {
        console.log('ICE candidate:', event.candidate);
      }
    };
  
    // 添加媒体流
    peerConnection.ontrack = (event) => {
      videoElement.value.srcObject = event.streams[0];
    };
  
    // 创建 offer
    peerConnection.createOffer().then((offer) => {
      return peerConnection.setLocalDescription(offer);
    }).then(() => {
      const offer = peerConnection.localDescription;
      // 发送 offer 到信令服务器
      fetch('http://your_signaling_server_url', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ offer: offer })
      }).then((response) => response.json())
        .then((answer) => {
          peerConnection.setRemoteDescription(answer);
        });
    }).catch((error) => {
      console.error('Error creating offer:', error);
    });
  });
  </script>
  
  <style scoped>
  .webrtc-container {
    display: flex;
    justify-content: center;
    align-items: center;
    height: 100vh;
    background-color: #f0f0f0;
  }
  
  .video-player {
    width: 100%;
    max-width: 800px;
    border: 2px solid #ccc;
    border-radius: 10px;
    box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
  }
  </style>