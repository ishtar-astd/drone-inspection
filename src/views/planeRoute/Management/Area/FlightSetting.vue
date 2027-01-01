<script setup lang="ts">
import { computed } from 'vue'
const props = defineProps<{ label:string, unit:string, min:number, max:number, jump:number }>()
const value = defineModel<number>({required:true})
const steps = computed(() => [-props.jump,-1,1,props.jump])
function change(step:number) {
  value.value = Math.max(props.min, Math.min(props.max, value.value + step))
}
</script>

<template>
  <div class="setting">
    <label>
      <span>{{ label }}</span>
      <input type="range" v-model.number="value" :min="min" :max="max" :aria-label="label" :aria-valuetext="value+' '+unit"/>
    </label>
    <div class="steps">
      <template v-for="step in steps" :key="step">
        <output v-if="step === 1">{{ value }} <small>{{ unit }}</small></output>
        <button type="button" @click="change(step)" :disabled="step<0 ? value<=min : value>=max"
          :aria-label="label + (step < 0 ? '减少' : '增加') + Math.abs(step) + unit">{{ step > 0 ? '+' : '' }}{{ step }}</button>
      </template>
    </div>
  </div>
</template>

<style scoped>
.setting { display:grid; gap:6px; min-width:0; }
label { display:grid; gap:7px; color:var(--subtle); }
input { width:100%; margin:0; height:14px; accent-color:var(--blue); cursor:pointer; }
.steps { display:grid; grid-template-columns:repeat(2,1fr) minmax(74px,2.4fr) repeat(2,1fr); gap:7px; align-items:center; }
output { color:var(--command-accent); font:bold 21px/1.3 Arial,sans-serif; text-align:center; white-space:nowrap; }
small { font-size:15px; }
button { min-height:32px; background:var(--panel); color:var(--command-text); border:1px solid var(--command-border); border-radius:5px; padding:0; font:600 13px Arial,sans-serif; cursor:pointer; }
button:enabled:hover { color:var(--command-accent-hover); border-color:var(--blue); }
</style>
