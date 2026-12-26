<template>
  <Teleport to="body">
    <div v-if="visible" class="stream-panel">
      <div class="panel-close" @click="close">×</div>
      <div class="streams-grid">
        <div 
          v-for="(stream, index) in streams" 
          :key="index"
          class="stream"
          :class="{ expanded: expandedIndex === index }"
          @click="toggleExpand(index)"
          ref="streamContainers"
        >
          <!-- flv.js 播放器将在这里动态创建 -->
          <div class="close-btn" @click.stop="removeStream(index)">×</div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script setup>
import { ref, watch, onMounted, nextTick } from 'vue';

// 引入 flv.js
import flvjs from 'flv.js';

const props = defineProps({
  visible: Boolean,
  streams: {
    type: Array,
    default: () => [
      "http://127.0.0.1:8080/live/" + (import.meta.env.VITE_SN_DOCK2_DEVICE || '') + "-81-0-0.flv",
      "http://127.0.0.1:8080/live/" + (import.meta.env.VITE_SN_DOCK2_GATEWAY || '') + "-165-0-7.flv",
      '', // 第三个视频流占位
      ''  // 第四个视频流占位
    ]
  }
});

const emit = defineEmits(['update:visible', 'update:streams']);

// 当前被展开的视频索引
const expandedIndex = ref(-1);
// 存储视频容器的引用
const streamContainers = ref([]);
// 存储flv播放器实例
const flvPlayers = ref([]);

// 播放视频函数
const playVideo = (container, url, index) => {
  if (!url || !flvjs.isSupported()) return;
  
  // 移除已存在的video元素和播放器实例
  const existingVideo = container.querySelector('video');
  if (existingVideo) {
    container.removeChild(existingVideo);
  }
  
  if (flvPlayers.value[index]) {
    flvPlayers.value[index].destroy();
    flvPlayers.value[index] = null;
  }
  
  // 创建新的video元素
  const videoElement = document.createElement('video');
  //完全隐藏所有控件
  videoElement.controls = false;
  videoElement.style.width = '100%';
  videoElement.style.height = '100%';
  videoElement.style.objectFit = 'cover';
  container.appendChild(videoElement);
  
  // 创建并初始化flv播放器
  try {
    const flvPlayer = flvjs.createPlayer({
      type: 'flv',
      url: Array.isArray(url) ? url[0] : url,
      isLive: true,
    }, {
      enableStashBuffer: false,
    });
    
    flvPlayer.attachMediaElement(videoElement);
    flvPlayer.load();
    flvPlayer.play();
    
    // 保存播放器实例
    flvPlayers.value[index] = flvPlayer;
    
    // 监听错误
    flvPlayer.on(flvjs.Events.ERROR, (errorType, errorDetail, errorInfo) => {
      console.error(`视频流 ${index} 错误:`, errorType, errorDetail, errorInfo);
    });
  } catch (error) {
    console.error(`初始化视频播放器 ${index} 失败:`, error);
  }
};

// 加载所有视频流
const loadAllVideos = async () => {
  await nextTick();
  
  if (!props.visible) return;
  
  streamContainers.value.forEach((container, index) => {
    if (container && props.streams[index]) {
      playVideo(container, props.streams[index], index);
    }
  });
};

// 销毁所有播放器
const destroyAllPlayers = () => {
  flvPlayers.value.forEach(player => {
    if (player) {
      player.destroy();
    }
  });
  flvPlayers.value = [];
};

watch(() => props.visible, async (newValue) => {
  if (newValue) {
    // 面板显示时加载视频
    await loadAllVideos();
  } else {
    // 面板关闭时重置状态和销毁播放器
    expandedIndex.value = -1;
    destroyAllPlayers();
  }
});

// 监听视频流变化
watch(() => props.streams, async () => {
  if (props.visible) {
    // 延迟执行以确保DOM已更新
    await nextTick();
    await loadAllVideos();
  }
}, { deep: true });

const close = () => {
  emit('update:visible', false);
};

const toggleExpand = (index) => {
  if (expandedIndex.value === index) {
    expandedIndex.value = -1; // 收起当前展开的视频
  } else {
    expandedIndex.value = index; // 展开点击的视频
  }
};

const removeStream = (index) => {
  // 销毁对应播放器
  if (flvPlayers.value[index]) {
    flvPlayers.value[index].destroy();
    flvPlayers.value[index] = null;
  }
  
  // 更新视频流数组
  const updatedStreams = [...props.streams];
  updatedStreams.splice(index, 1);
  emit('update:streams', updatedStreams);
};

// 组件卸载时清理资源
onMounted(() => {
  // 初始加载
  if (props.visible) {
    loadAllVideos();
  }
});

// 监听组件卸载
import { onUnmounted } from 'vue';
onUnmounted(() => {
  destroyAllPlayers();
});
</script>

<style scoped>
.stream-panel {
  position: fixed;
  top: 20px;
  right: 20px;
  width: 640px;
  height: 640px;
  background: #0f0f1b;
  border: 1px solid #0ff;
  box-shadow: 0 0 20px rgba(0, 255, 255, 0.4);
  z-index: 99999;
  padding: 12px;
  box-sizing: border-box;
}

.panel-close {
  position: absolute;
  top: 10px;
  right: 10px;
  font-size: 20px;
  color: white;
  cursor: pointer;
}

.streams-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  grid-template-rows: repeat(2, 1fr);
  gap: 10px;
  width: 100%;
  height: 100%;
  padding-top: 20px; /* 为关闭按钮留出空间 */
}

.stream {
  position: relative;
  background: #444;
  overflow: hidden;
}

.close-btn {
  position: absolute;
  top: 5px;
  right: 5px;
  background: rgba(0, 0, 0, 0.5);
  color: white;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-size: 12px;
  z-index: 10;
}

.stream.expanded {
  position: absolute;
  top: 50px;
  left: 20px;
  right: 20px;
  bottom: 20px;
  z-index: 20;
  background: #000;
}
</style>