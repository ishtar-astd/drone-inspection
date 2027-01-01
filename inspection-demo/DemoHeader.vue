<script setup lang="ts">
import { onMounted, onBeforeUnmount, ref } from 'vue'
import { HomeFilled, MessageBox, Promotion, Platform, HelpFilled, UserFilled, ArrowDown, Refresh, FullScreen } from '@element-plus/icons-vue'
import logo from '../src/assets/images/myindex/image/072.png'

defineProps<{ stage: number, busy: boolean }>()
const emit = defineEmits<{ change: [number], draw: [], focusMap: [], upload: [], help: [], reset: [], full: [] }>()
const menu = ref('')
const top = ref<HTMLElement>()
const now = ref(new Date())
const timer = window.setInterval(() => now.value = new Date(), 1000)
const items = [
  { label: '首页', icon: HomeFilled, entries: [] },
  { label: '航线空域管理', icon: MessageBox,
    entries: [{ text: '定位巡检区', act: () => emit('focusMap') },{ text: '恢复示例航线', act: () => emit('reset') }] },
  { label: '航线规划', icon: Promotion,
    entries: [{ text: '二维航线规划', act: () => emit('change',0) }, { text: '绘制建筑巡检区', act: () => emit('draw') }] },
  { label: '数据管理与分析', icon: Platform,
    entries: [{ text: '巡检画面', act: () => emit('change',1) }, { text: '违建识别', act: () => emit('change',2) }] },
  { label: '信息管理', icon: HelpFilled,
    entries: [{ text: '选择巡检素材', act: () => emit('upload') }, { text: '操作说明', act: () => emit('help') }] },
]
function toggle(key: string) {
  menu.value = menu.value === key ? '' : key
}
function close(e: Event) {
  if (!top.value?.contains(e.target as Node)) menu.value = ''
}
onMounted(() => window.addEventListener('pointerdown',close))
onBeforeUnmount(() => {
  clearInterval(timer)
  window.removeEventListener('pointerdown',close)
})
</script>

<template>
  <header ref="top" class="command-header" @keydown.esc="menu=''">
    <button class="brand" aria-label="智安慧翼首页" @click="menu=''; emit('change',0)"><img :src="logo" alt=""/>智安慧翼</button>
    <nav aria-label="主导航">
      <div v-for="(item,i) in items" :key="item.label">
        <button :class="{current:menu === item.label || (!menu && i === (stage ? 3 : 2))}"
          :disabled="busy" :aria-expanded="i ? menu===item.label : undefined"
          @click="i ? toggle(item.label) : (menu='', emit('change',0))">
          <component :is="item.icon"/>{{ item.label }}
        </button>
        <div class="menu" v-if="menu===item.label">
          <button v-for="entry in item.entries" :key="entry.text" @click="menu='';entry.act()">{{ entry.text }}</button>
        </div>
      </div>
    </nav>
    <div class="account">
      <button class="round" title="重置演示" aria-label="重置演示" :disabled="busy" @click="menu='';emit('reset')"><Refresh/></button>
      <button class="round" title="全屏" aria-label="切换全屏" @click="menu='';emit('full')"><FullScreen/></button>
      <button class="user" :aria-expanded="menu==='user'" @click="toggle('user')">
        <span><UserFilled/></span>账户<ArrowDown/>
      </button>
      <div v-if="menu==='user'" class="menu"><small>本地演示账户</small><button @click="menu='';emit('help')">使用说明</button></div>
    </div>
  </header>
  <div class="context">
    <span>航线规划</span><i>/</i><b>二维航线规划</b>
    <template v-if="stage"><i>/</i><b>{{ stage===1?'巡检画面':'违建识别' }}</b></template>
    <time>{{ now.toLocaleTimeString('zh-CN', {hour12:false}) }}</time>
    <button @click="emit('help')">演示模式</button>
  </div>
</template>

<style scoped>
.command-header,.context { padding:0 clamp(14px,3vw,48px); background:var(--command-header); border-bottom:1px solid var(--command-border); color:var(--muted) }
.command-header { display:grid; grid-template-columns:auto minmax(0,1fr) auto; align-items:center; gap:clamp(10px,1.8vw,30px); min-height:63px; z-index:20; position:relative }
.brand { font-size:18px; font-weight:700; color:var(--text); gap:9px }
.brand img { width:38px; height:38px; object-fit:contain }
nav,.account,.context { display:flex; align-items:center }
nav { justify-content:center; gap:4px }
nav>div,.account { position:relative }
nav>div>button { padding:0 11px; font-size:14px; height:43px; border-radius:7px }
svg { width:18px; height:18px }
.current, nav button:hover:enabled,.menu button:hover:enabled { background:var(--command-accent-soft); color:var(--accent) }
.account { gap:8px; color:var(--accent) }
.round { width:24px; height:24px; border-radius:50%; border:1px solid var(--edge); background:var(--surface) }
.round:hover:enabled { border-color:var(--accent) }
.round svg,.user>svg { width:13px; height:13px }
.user { gap:10px }
.user span { display:grid; place-items:center; width:28px; height:28px; background:var(--command-accent-soft); border-radius:50%; margin-right:8px }
.user span svg { width:15px; height:15px }
.context { min-height:39px; font-size:13px; gap:10px }
.context i { font-style:normal; opacity:.65 }
.context b { font-weight:500; color:var(--text) }
.context time { margin-left:auto; font-size:14px }
.context button { color:var(--accent); font-size:12px }
.menu { position:absolute; top:calc(100% + 7px); left:0; z-index:2; background:var(--surface); padding:6px; border:1px solid var(--edge); border-radius:8px; box-shadow:0 10px 22px #170d1b77; min-width:156px; display:grid; gap:3px }
.menu button,.menu small { padding:9px; text-align:left; justify-content:start; border-radius:5px; color:var(--muted) }
.account .menu { left:auto; right:0 }
@media(max-width:1050px) {
  nav>div>button { padding:0 7px; gap:5px }
  .command-header,.context { padding:0 14px }
}
@media(max-width:960px) {
  .command-header { grid-template-columns:1fr auto; row-gap:0; padding-block:6px }
  .account { grid-area:1/2 }
  nav { grid-column:1/-1; justify-content:space-between }
  nav>div>button { height:35px; font-size:13px }
  nav>div:last-child .menu,nav>div:nth-child(4) .menu { left:auto; right:0 }
  .context { min-height:32px }
}
@media(max-width:620px) {
  .command-header { padding:6px 10px }
  .brand img { width:30px; height:30px }
  .brand { font-size:16px }
  nav svg,.context time,.context>span,.context>i:first-of-type { display:none }
  .context button { margin-left:auto }
  nav>div>button { font-size:12px; padding:0 4px; height:30px }
  nav { margin-top:4px; gap:0 }
  .context { padding:0 12px; font-size:12px; min-height:28px }
}
@media(max-width:360px) { nav>div>button { font-size:11px; padding:0 2px } }
</style>
