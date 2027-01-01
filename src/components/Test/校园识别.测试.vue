<template>
  <div class="container">
    <h2>RTMP 流播放器（SRS）</h2>

    <!-- 推流部分 -->
    <input type="file" accept="video/*" @change="handleFileChange" />
    <button @click="startPushStream" :disabled="!selectedFile">开始推流</button>

    <!-- FLV 拉流播放 -->
    <div class="video-box">
      <h3>FLV 拉流</h3>
      <video ref="videoElement" class="video-js vjs-default-skin" controls></video>
      <button @click="startPlayback">开始播放</button>
    </div>

    <!-- YOLO 检测帧流 -->
    <div class="frame-box">
      <h3>YOLO 检测流</h3>
      <div class="frame-wrapper">
        <img :src="detectionFrameSrc" alt="YOLO Stream" class="frame-image" />
        <button class="zoom-button" @click="zoomImage(detectionFrameSrc)">🔍</button>
      </div>
    </div>

    <!-- 放大模态框 -->
    <div v-if="isZoomed" class="modal" @click.self="closeZoom">
      <span class="close-btn" @click="closeZoom">&times;</span>
      <img :src="zoomedImageSrc" class="modal-content" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted,onUnmounted } from 'vue'
import flvjs from 'flv.js'
import axios from 'axios'
import use_CSRF_token from '@/store/report/report.js'
// 获取 CSRF Token
let csrfToken = null
async function fetchCsrfToken() {
const token = new use_CSRF_token()
  try {
    const response = await axios.get('/api/csrf/')
    csrfToken = response.data.csrfToken
    console.log("CSRF Token:", csrfToken)
    console.log("前端已写入token进pinia")
    token.setCsrfToken(csrfToken)
  } catch (error) {
    console.error("Error fetching CSRF token:", error.response?.data || error.message)
  }

}

// WebSocket 相关
let detectionSocket = null

// 推流相关
const selectedFile = ref(null)
const handleFileChange = (event) => {
  selectedFile.value = event.target.files[0]
}

const startPushStream = async () => {
  if (!selectedFile.value) return

  const formData = new FormData()
  formData.append('video', selectedFile.value)

  try {
    console.log("POST携带csrfToken:",csrfToken)
    const response = await axios.post('/api/push_stream/', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
        'X-CSRFToken': csrfToken
      },
      withCredentials: true,
      timeout: 60000 
    })

    alert('推流成功！')
    console.log(response.data)

    // 推流成功后启动检测
    startDetection()

  } catch (error) {
    alert('推流失败，请查看控制台日志')
    console.error(error)
  }
}

// 启动检测 - 发送 "start" 指令给后端
function startDetection() {
  if (!detectionSocket || detectionSocket.readyState !== WebSocket.OPEN) {
    // console.warn("WebSocket 未连接或正在连接中，稍后尝试发送 start")
    setTimeout(startDetection, 500)
    return
  }

  detectionSocket.send("start")
  console.log("✅ 已通过 WebSocket 发送 'start' 指令，请求开始 YOLO 检测")
}

// 拉流相关
const streamUrl = ref('http://127.0.0.1:8080/live/stream.flv')
const videoElement = ref(null)
let player = null

const initPlayer = () => {
  if (player) {
    player.destroy()
    player = null
  }

  if (flvjs.isSupported()) {
    player = flvjs.createPlayer({
      type: 'flv',
      url: streamUrl.value,
      isLive: true,
      cors: true,
      enableWorker: true,
      enableStashBuffer: false
    })

    player.attachMediaElement(videoElement.value)
    player.load()
  }
}

const startPlayback = () => {
  initPlayer()
  player.play().catch(err => {
    console.error('播放失败:', err)
    alert('播放失败，请检查流地址或网络连接')
  })
}

const detectionFrameSrc = ref('')

function connectDetectionWebSocket() {
  detectionSocket = new WebSocket(`ws://127.0.0.1:8004/ws/detection/`)
  detectionSocket.binaryTpye = 'blob'

  let lastUrl = null

detectionSocket.onmessage = (event) => {
  const blob = new Blob([event.data], { type: 'image/jpeg' });
  const url = URL.createObjectURL(blob);

  if (lastUrl) URL.revokeObjectURL(lastUrl);
  detectionFrameSrc.value = url;
  lastUrl = url;
};

  detectionSocket.onerror = (error) => {
    console.error('WebSocket (detection) 错误:', error)
  }

  detectionSocket.onclose = () => {
    console.log('WebSocket (detection) 已关闭，尝试重新连接...')
    setTimeout(connectDetectionWebSocket, 3000)
  }
}
onMounted(() => {
  fetchCsrfToken()
 
  connectDetectionWebSocket()
  // startDetection()
  
})

// onUnmounted(() => {
//   token.deleteCsrfToken()
// })

// 帧放大缩小
const isZoomed = ref(false)
const zoomedImageSrc = ref('')

function zoomImage(src) {
  zoomedImageSrc.value = src
  isZoomed.value = true
}

function closeZoom() {
  zoomedImageSrc.value = ''
  isZoomed.value = false
}
</script>

<style scoped>
.container {
  display: flex;
  justify-content: space-around;
  align-items: flex-start;
  padding: 20px;
  flex-wrap: wrap; /* 自动换行 */
}

.video-box, .frame-box {
  width: 30%;
  min-width: 300px;
  margin: 10px;
  text-align: center;
  position: relative;
}

.video-js {
  width: 100%;
  height: auto;
  max-height: 450px;
}

.frame-wrapper {
  position: relative;
  width: 100%;
  max-width: 800px;
  height: 450px;
  overflow: hidden;
  margin: 0 auto;
  border: 1px solid #ccc;
}

.frame-image {
  width: 100%;
  height: 100%;
  object-fit: contain;
  background-color: #000;
}

.zoom-button {
  position: absolute;
  bottom: 10px;
  right: 10px;
  background-color: rgba(0, 0, 0, 0.6);
  color: white;
  border: none;
  padding: 8px 12px;
  font-size: 16px;
  cursor: pointer;
  border-radius: 4px;
}

/* 放大模态框样式 */
.modal {
  position: fixed;
  z-index: 999;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.8);
  display: flex;
  justify-content: center;
  align-items: center;
}

.modal-content {
  max-width: 90%;
  max-height: 90%;
  object-fit: contain;
}

.close-btn {
  position: absolute;
  top: 20px;
  right: 35px;
  color: white;
  font-size: 40px;
  font-weight: bold;
  cursor: pointer;
}
</style>