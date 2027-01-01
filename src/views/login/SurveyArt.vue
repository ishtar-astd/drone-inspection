<script setup lang="ts">
// Orthographic blocks and survey path share the same map coordinates.
const blocks = [
  [1, 2, 1.7, 2.5, 1.5], [3.3, 2, 1.2, 2.5, 2.2], [5.7, 1, 2.7, 1.3, 1.4],
  [5.7, 3, 1.3, 1.8, 3.1], [1.6, 5.6, 3, 1.7, 1.3], [5.8, 5.9, 1.2, 2.6, 1.8],
  [8.2, 4.3, 1.2, 2, 1.3], [3, 8, 1.6, 1, .7], [8.1, 7, 1.5, 1.6, .8],
].sort(([x, y], [a, b]) => x + y - a - b)
const point = (x:number, y:number, z=0) => [360 + 30 * (x-y), 186 + 15 * (x+y) - 37 * z].join(',')
const route = [[1,8],[1,1],[4,1],[4,8],[7,8],[7,1],[9,1]]
</script>

<template>
  <svg viewBox="0 0 720 600" class="survey-art" aria-hidden="true" fill="none" stroke="currentColor">
    <g transform="translate(360 333)">
      <ellipse rx="343" ry="172" stroke-dasharray="1 5" stroke-width="4" opacity=".56"/>
      <ellipse rx="327" ry="163" opacity=".4"/>
      <ellipse rx="261" ry="130" opacity=".4"/>
      <path d="M-346 0H346M0-295V239" opacity=".5" stroke-dasharray="7 6"/>
      <path v-for="x in [-310,310]" :key="x" :transform="'translate('+x+' 0)'" d="M-10 -210h20m-10 -10v20M-10 210h20m-10 -10v20"/>
    </g>
    <g opacity=".32">
      <path v-for="i in 11" :key="i" :d="'M'+point(i-1,0)+'L'+point(i-1,10)+'M'+point(0,i-1)+'L'+point(10,i-1)"/>
    </g>
    <g v-for="([x,y,w,d,h],i) in blocks" :key="i" stroke-linejoin="round">
      <polygon :points="[point(x,y+d,h),point(x+w,y+d,h),point(x+w,y+d),point(x,y+d)].join(' ')" fill="var(--command-raised)"/>
      <polygon :points="[point(x+w,y,h),point(x+w,y+d,h),point(x+w,y+d),point(x+w,y)].join(' ')" fill="var(--command-border)"/>
      <polygon :points="[point(x,y,h),point(x+w,y,h),point(x+w,y+d,h),point(x,y+d,h)].join(' ')" :fill="i === 4 ? 'var(--survey)' : 'var(--command-panel)'"/>
      <path v-for="floor in Math.floor(h*3)" :key="floor" :d="'M'+point(x,y+d,floor*.28)+'L'+point(x+w,y+d,floor*.28)+'L'+point(x+w,y,floor*.28)" opacity=".4"/>
    </g>
    <g stroke-width="1.65">
      <polyline :points="route.map(([x,y]) => point(x,y,3.7)).join(' ')" stroke-dasharray="7 4"/>
      <circle v-for="([x,y],i) in route" :key="i" :cx="360+30*(x-y)" :cy="49.1+15*(x+y)" r="5" fill="var(--survey)"/>
    </g>
    <g transform="translate(450 124)">
      <ellipse rx="91" ry="45" fill="var(--survey)" fill-opacity=".22" stroke-dasharray="2 3"/>
      <path d="M-57-17L57 17M-57 17L57-17" stroke-width="6"/>
      <g v-for="(pos,i) in ['-57 -17','57 17','-57 17','57 -17']" :key="i" :transform="'translate('+pos+')'">
        <ellipse rx="26" ry="12" fill="var(--command-panel)" stroke-width="1.5"/>
        <path d="m-20 4 40-8" stroke-width="2.5"/><circle r="3" fill="currentColor"/>
      </g>
      <path d="M-22-8L0-16L22-8V9L0 17L-22 9Z" fill="currentColor"/>
      <path d="M-22-8L0-16L22-8L0 1Z" fill="var(--survey)"/>
      <circle cy="16" r="6" fill="var(--command-panel)" stroke-width="2"/>
      <circle cy="16" r="2.5" fill="currentColor"/>
    </g>
  </svg>
</template>

<style scoped>
.survey-art {
  --survey:var(--marker,var(--command-accent));
  position:absolute; width:min(55vw,calc(100vw - 530px),870px); max-height:90vh;
  top:50%; left:30%; transform:translate(-50%,-50%); color:var(--command-accent);
  pointer-events:none;
}
@media(max-width:1110px) { .survey-art { left:25%; } }
@media(max-width:820px) { .survey-art { left:19%; } }
@media(max-width:720px) {
  .survey-art { left:50%; top:12px; height:min(39vh,320px); width:96vw; transform:translateX(-50%); }
}
</style>
