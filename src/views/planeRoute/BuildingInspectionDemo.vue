<script setup lang="ts">
import { ref, onBeforeUnmount } from 'vue'
import { photos } from './inspectionSession'
import InspectionVideo from './InspectionVideo.vue'
const props = defineProps<{ position?: { altitude:number, speed:number } }>()
const emit = defineEmits(['back','plan'])
const frame = ref<HTMLIFrameElement>()
const videoMode = ref(true)
function showPhotos() {
  const target = frame.value?.contentWindow
  if (photos.value.length) target?.postMessage({ type:'inspection:photos', files:photos.value }, location.origin)
  target?.postMessage({ type:'inspection:view', height:props.position?.altitude, speed:props.position?.speed }, location.origin)
}
function receive(event: MessageEvent) {
  if (event.origin !== location.origin || event.source !== frame.value?.contentWindow) return
  if (!['inspection:back','inspection:plan','inspection:video'].includes(event.data?.type)) return
  if (Array.isArray(event.data.files)) photos.value = event.data.files
  if (event.data.type === 'inspection:video') videoMode.value = true
  else if (event.data.type === 'inspection:back') emit('back')
  else emit('plan')
}
window.addEventListener('message',receive)
onBeforeUnmount(() => window.removeEventListener('message',receive))
</script>
<template>
  <InspectionVideo v-if="videoMode" @back="emit('back')" @plan="emit('plan')" @photos="videoMode=false"/>
  <iframe v-else ref="frame" class="inspection-photos" title="违建巡检照片"
    src="/inspection-demo.html?embedded=1" @load="showPhotos"/>
</template>
<style scoped>
.inspection-photos { display:block; width:100%; height:100%; border:0; background:var(--command-background); }
</style>
