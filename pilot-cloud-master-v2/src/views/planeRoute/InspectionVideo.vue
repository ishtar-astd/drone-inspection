<script setup lang="ts">
import { useInspectionPlayback, clock, number } from './useInspectionPlayback'
import { VideoPlay, VideoPause, RefreshLeft, Back, View, Hide } from '@element-plus/icons-vue'
import record from './inspection-video.json'

defineProps<{ preview?: boolean }>()
defineEmits(['back', 'plan', 'photos'])
const duration = record.frames / record.fps
const { video, playing, ready, failed, overlay, at, selected, boxes, sync, onPlay, onPause,
  seek, play, toggle, locate } = useInspectionPlayback(() => record)
</script>

<template>
  <div class="inspection-replay">
    <section class="movie">
      <div class="source">
        <strong>无人机巡检实拍</strong>
        <span>{{ record.source }}　{{ clock(record.inSec) }} – {{ clock(record.outSec) }}</span>
        <button class="ghost" :aria-pressed="overlay" @click="overlay = !overlay">
          <el-icon><View v-if="overlay"/><Hide v-else/></el-icon>{{ overlay ? '隐藏检测框' : '显示检测框' }}
        </button>
      </div>
      <div class="projection">
        <div class="film" @click="toggle">
          <video ref="video" :src="'/inspection-media/rooftops.mp4'" autoplay muted playsinline preload="auto"
            @loadeddata="ready = true" @playing="onPlay" @pause="onPause" @ended="onPause"
            @seeked="sync" @error="failed = true" aria-label="住宅区无人机巡检实拍"/>
          <template v-if="ready && overlay">
            <div v-for="box in boxes" :key="box.id" class="detection" :class="{selected:selected===box.id}"
              :style="box.style"><b>{{ number(box.id) }}</b></div>
          </template>
          <div v-if="!ready" class="wait">{{ failed ? '视频加载失败，请检查本地演示文件' : '正在加载航拍片段…' }}</div>
        </div>
      </div>
      <div class="transport">
        <button class="ghost" :aria-label="playing ? '暂停视频' : '播放视频'" :disabled="!ready" @click="toggle">
          <el-icon :size="24"><VideoPause v-if="playing"/><VideoPlay v-else/></el-icon>
        </button>
        <span>{{ clock(at) }}</span>
        <input type="range" min="0" :max="duration" :step="1/record.fps" :value="at"
          :disabled="!ready" aria-label="视频进度" @input="seek(($event.target as HTMLInputElement).valueAsNumber)"/>
        <span>{{ clock(duration) }}</span>
        <button class="ghost" aria-label="重新播放" :disabled="!ready" @click="seek(0); play()">
          <el-icon :size="18"><RefreshLeft/></el-icon>
        </button>
      </div>
    </section>
    <aside>
      <div class="panel">
        <h2>违建巡检</h2>
        <div class="actions">
          <button v-if="!preview" class="ghost" @click="$emit('back')"><el-icon><Back/></el-icon>返回飞行</button>
          <button class="ghost" @click="$emit('plan')">{{ preview ? '返回规划' : '航线规划' }}</button>
        </div>
      </div>
      <div class="panel results">
        <h2>片段检测结果 <em>{{ record.tracks.length }}</em></h2>
        <div class="content">
          <p class="model">{{ record.model }} · 逐帧回放</p>
          <p>当前画面检出 {{ ready ? boxes.length : 0 }} 处</p>
          <button v-for="(track,id) in record.tracks" :key="id" class="target"
            :class="{active: selected===id}" :disabled="!ready" @click="locate(id)">
            <span><b>{{ number(id) }}</b> 待核查建筑</span>
            <small>峰值置信度 {{ (track.peak * 100).toFixed(1) }}%</small>
            <em>{{ clock(track.bestFrame / record.fps) }} <el-icon><VideoPlay/></el-icon></em>
          </button>
          <p>点击目标可暂停在置信度最高的画面。</p>
          <p>检测框来自本段实拍的预先分析，是否违建需人工核查。</p>
        </div>
      </div>
      <RouterLink class="gallery" to="/planeRoute/video-inspection">导入视频检测</RouterLink>
      <button v-if="!preview" class="gallery" @click="$emit('photos')">切换到照片检测</button>
    </aside>
  </div>
</template>

<style scoped>
.inspection-replay {
  position:relative; width:100%; height:100%; z-index:12; padding:16px;
  display:grid; grid-template-columns:minmax(0,1fr) clamp(276px,21vw,360px); gap:16px;
  background:var(--command-background); color:var(--command-text); font-size:14px;
  box-sizing:border-box; line-height:1.5; font-variant-numeric:tabular-nums;
}
.movie, .panel {
  border-radius:8px; border:1px solid var(--command-border); background:var(--command-panel);
  overflow:hidden;
}
.movie { min-height:0; display:flex; flex-direction:column; }
.source,.transport,.actions,.ghost { display:flex; align-items:center; gap:12px; }
.source,.transport { flex:none; min-height:52px; padding:0 16px; }
.source strong { font-size:16px; }
.source span, .transport span { color:var(--command-muted); font-size:13px; }
.source button { margin-left:auto; }
.transport input { flex:1; min-width:40px; accent-color:var(--command-accent); cursor:pointer; }
.projection {
  flex:1; min-height:0; display:grid; place-items:center; background:#0d0b10; container-type:size;
}
.film { position:relative; width:min(100%,177.77778cqh); aspect-ratio:16/9; cursor:pointer; }
.film video { width:100%; height:100%; display:block; }
.wait { position:absolute; inset:0; display:grid; place-items:center; color:var(--command-muted); }
.detection {
  position:absolute; pointer-events:none; border:2px solid #ff812f; background:#ff842314;
  box-shadow:0 0 0 1px #54290799; box-sizing:border-box;
}
.detection b {
  position:absolute; top:-2px; left:-2px; color:white; font-size:13px; background:#bc430e;
  border-radius:0 0 4px 0; padding:2px 6px;
}
.detection.selected { outline:2px solid white; outline-offset:2px; }
aside { min-height:0; display:flex; flex-direction:column; gap:12px; overflow:auto; }
.panel { flex:none; }
button { cursor:pointer; border:0; font:inherit; color:inherit; background:none; }
button:disabled { opacity:.55; cursor:default }
.ghost { gap:6px; color:var(--command-accent); padding:4px; }
.ghost:hover { color:var(--command-accent-hover); }
h2 { display:flex; align-items:center; gap:9px; margin:0; font-size:16px; padding:13px 16px; border-bottom:1px solid #ffffff14; }
h2::before { content:''; width:3px; height:16px; background:var(--command-accent); border-radius:3px; }
.actions { justify-content:space-between; padding:8px 12px; }
.content { padding:14px 16px; }
p { margin:0; font-size:13px; color:var(--command-muted); }
p + p { margin-top:6px; }
.model { color:var(--command-green); }
em,b { font-style:normal; color:var(--command-accent); }
.target {
  width:100%; display:grid; grid-template-columns:1fr auto; gap:5px; text-align:left; margin:12px 0;
  padding:12px; background:var(--command-raised); border-radius:6px; border:1px solid var(--command-border);
}
.target:hover,.target.active { border-color:var(--command-accent); }
.target em { grid-area:1/2/3/3; display:flex; align-items:center; gap:6px; }
.target small { font-size:12px; color:var(--command-muted); }
.gallery { padding:10px; color:var(--command-accent-ink); background:var(--command-accent); border-radius:6px; text-align:center; text-decoration:none; }
@media(max-width:850px) {
  .inspection-replay { grid-template-columns:1fr; grid-template-rows:minmax(320px,60vh) auto; overflow:auto; padding:8px; }
  aside { overflow:visible; }
  .source span { display:none; }
}
</style>
