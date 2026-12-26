<script setup lang="ts">
const paths = {
  route: 'M8 6h8a3.5 3.5 0 0 1 0 7H8a3 3 0 0 0 0 6h7 M8 6a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0 M21 19a2.5 2.5 0 1 1-5 0 2.5 2.5 0 1 1 5 0',
  camera: 'M4 5h11a2 2 0 0 1 2 2v10a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V7a2 2 0 0 1 2-2 M17 10l5-3v10l-5-3',
  scan: 'M3 8V5a2 2 0 0 1 2-2h3 M16 3h3a2 2 0 0 1 2 2v3 M21 16v3a2 2 0 0 1-2 2h-3 M8 21H5a2 2 0 0 1-2-2v-3 M7 11l5-4 5 4 M8 11v5h8v-5',
  expand: 'M3 9V3h6 M15 3h6v6 M21 15v6h-6 M9 21H3v-6',
  shrink: 'M9 3v6H3 M21 9h-6V3 M15 21v-6h6 M3 15h6v6',
  reset: 'M3 4v6h6 M3 10a9 9 0 1 1 2 8',
  upload: 'M6 18H5a4.5 4.5 0 0 1-.5-8.97 7 7 0 0 1 13.6-1A5 5 0 0 1 19 18h-1 M12 21V11m-4 4 4-4 4 4',
  height: 'M4 20h16 M4 4h16 M12 7v10m-3-7 3-3 3 3m-6 4 3 3 3-3',
  speed: 'M3 18a10 10 0 1 1 18 0H3 M12 14l5-6 M12 6v1 M6 9l1 1 M4 14h1 M19 14h1',
  spacing: 'M4 4v16 M20 4v16 M7 12h10 M10 9l-3 3 3 3m4-6 3 3-3 3',
  minus: 'M5 12h14', plus: 'M5 12h14 M12 5v14',
  check: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M7.5 12l3 3 6-6',
  takeoff: 'M2 21h20 M3 11l2-1 4 2 4-2-5-6 2-1 7 5 3-1.5q3-.5 2 2.5L9 16l-3 .2z',
  polygon: 'M3 6h4v4H3z M16 3h4v4h-4z M17 16h4v4h-4z M5 17h4v4H5z M7 7l9-2 M19 7v9 M17 18l-8 1 M6 17l-1-7',
  hand: 'M5 13V7a1.75 1.75 0 0 1 3.5 0v5-8a1.75 1.75 0 0 1 3.5 0v8-7a1.75 1.75 0 0 1 3.5 0v7-5a1.75 1.75 0 0 1 3.5 0v8a7.5 7.5 0 0 1-13.5 4L2 14q0-3 3-1l2.5 2',
  undo: 'M4 10l5-5M4 10l5 5M4 10h10q7 0 7 9',
  trash: 'M3 6h18 M6 6l1 15h10l1-15 M9 6V3h6v3 M10 10v7m4 0v-7',
  close: 'M6 6l12 12M6 18 18 6',
  locate: 'M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0 M12 2v4 M12 18v4 M2 12h4 M18 12h4 M14 12a2 2 0 1 1-4 0 2 2 0 1 1 4 0',
  layers: 'M2 7l10-5 10 5-10 5z M2 12l10 5 10-5 M2 17l10 5 10-5',
  timer: 'M20 14a8 8 0 1 1-16 0 8 8 0 1 1 16 0 M10 2h4 M12 2v4 M18 8l2-2 M12 10v4l3 1',
  pin: 'M20 10c0 5-8 12-8 12S4 15 4 10a8 8 0 1 1 16 0M15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  area: 'M3 9V3h6 M15 3h6v6 M21 15v6h-6 M9 21H3v-6 M7 7h10v10H7z',
  left: 'M15 5l-7 7 7 7', right: 'M9 5l7 7-7 7',
  box: 'M4 4h4v4H4z M16 16h4v4h-4z M8 6h10v10 M16 18H6V8',
  info: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M12 16v-5 M12 7.5v.1',
  play: 'M6 3l14 9-14 9z',
  pause: 'M8 5v14 M16 5v14',
  return: 'M20 12H4m7-7-7 7 7 7',
  help: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0 M9 9a3 3 0 1 1 5 2.2q-2 1-2 2.8 M12 17v.1',
}
defineProps<{ name: keyof typeof paths }>()
</script>
<template>
  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"
    stroke-linejoin="round" class="icon" aria-hidden="true"><path :d="paths[name]" /></svg>
</template>
