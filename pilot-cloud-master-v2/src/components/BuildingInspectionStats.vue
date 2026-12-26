<template>
  <dl class="inspection-stats command-panel" aria-label="建筑巡检统计">
    <div v-for="item in items" :key="item.label" class="inspection-stat">
      <el-icon class="stat-icon" :data-tone="item.tone"><component :is="item.icon" /></el-icon>
      <div>
        <dt>{{ item.label }}</dt>
        <dd><strong>{{ item.count }}</strong> {{ item.unit }}</dd>
      </div>
    </div>
  </dl>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { CircleCheck, Clock, Location, MapLocation, Remove } from '@element-plus/icons-vue'
import { useBuildingInspection } from '@/store/buildingInspection'

const props = defineProps<{ areaCount?: number }>()
const inspection = useBuildingInspection()

const items = computed(() => {
  const checkedCount = inspection.findings.filter(item => item.status === '已核查').length
  const result = [
    { label: '识别线索', count: inspection.findings.length, unit: '条', icon: Location, tone: '' },
    { label: '待核查', count: inspection.pendingCount, unit: '条', icon: Clock, tone: '待核查' },
    { label: '已核查', count: checkedCount, unit: '条', icon: CircleCheck, tone: '已核查' },
  ]

  if (props.areaCount !== undefined) {
    result.unshift({ label: '巡检区', count: props.areaCount, unit: '处', icon: MapLocation, tone: '' })
  } else {
    const excludedCount = inspection.findings.filter(item => item.status === '已排除').length
    result.push({ label: '已排除', count: excludedCount, unit: '条', icon: Remove, tone: '' })
  }
  return result
})
</script>

<style scoped>
.inspection-stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); margin: 0; }
.inspection-stat { display: flex; align-items: center; gap: 9px; padding: 12px 14px; }
.inspection-stat + .inspection-stat { border-left: 1px solid var(--command-border); }
dt, dd { margin: 0; color: var(--command-muted); font-size: 13px; }
dd { line-height: 1.15; }
strong { color: var(--command-text); font-size: 24px; font-weight: 700; font-variant-numeric: tabular-nums; }
.stat-icon { width: 34px; height: 34px; flex: none; border-radius: 7px; color: var(--command-accent); background: var(--command-accent-soft); font-size: 18px; }
.stat-icon[data-tone="待核查"] { color: var(--command-amber); background: var(--command-amber-soft); }
.stat-icon[data-tone="已核查"] { color: var(--command-green); background: var(--command-green-soft); }

@media (max-width: 560px) {
  .inspection-stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .inspection-stat:nth-child(3) { border-left: 0; }
  .inspection-stat:nth-child(n+3) { border-top: 1px solid var(--command-border); }
}
</style>
