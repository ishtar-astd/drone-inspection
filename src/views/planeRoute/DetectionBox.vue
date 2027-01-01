<script setup lang="ts">
defineProps<{
  box: { label: string, inset: boolean, end: boolean, gap: boolean, style: Record<string,string> }
  selected: boolean
}>()
</script>

<template>
  <div class="detection" :class="{selected, gap:box.gap}" :style="box.style">
    <b :class="{inset:box.inset, end:box.end}">{{ box.label }}</b>
  </div>
</template>

<style scoped>
.detection {
  position:absolute; box-sizing:border-box; pointer-events:none;
  border:2px solid #ffb21a; box-shadow:0 0 0 1px #43290080;
}
.detection b {
  position:absolute; left:-2px; bottom:100%; padding:2px 5px;
  white-space:nowrap; border-radius:3px 3px 0 0; color:#ffbf30;
  font:700 clamp(11px,1.45cqw,19px)/1.2 Arial,sans-serif; font-variant-numeric:tabular-nums;
  background:#160f05d9;
}
.detection b.inset { bottom:auto; top:100%; border-radius:0 0 3px 3px; }
.detection b.end { left:auto; right:-2px; }
.detection.gap { border-style:dashed; }
.detection.selected { z-index:1; outline:2px solid white; outline-offset:2px; }
</style>
