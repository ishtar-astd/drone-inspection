<template>
  <div class="drone-inspection-report">
    <el-row :gutter="20">
      <el-col :lg="24" :xs="24">
        <div class="report-header">
          <h1 style="font-size: 18px;margin: 5px;font-weight: bold;"><el-icon><Document /></el-icon>无人机航线报告简报</h1>
          <p>报告日期: {{ reportDate }}</p>
        </div>
        <div class="report-content">
          <h3 style="font-weight: bold;"><el-icon><Histogram /></el-icon>巡检概览</h3>
          <p>{{ inspectionOverview }}</p>
          <h3 style="font-weight: bold;"><el-icon><WarningFilled /></el-icon>巡检发现的问题</h3>
          <ul>
            <li v-for="issue in inspectionIssues" :key="issue">
              {{ issue }}
            </li>
          </ul>
          <h3 style="font-weight: bold;"><el-icon><List /></el-icon>结论与建议</h3>
          <p>{{ conclusionAndRecommendations }}</p>
          <h3 style="font-weight: bold;"><el-icon><VideoCameraFilled /></el-icon>附加图片或视频</h3>
          <p v-if="!attachments.length">暂无关联巡检影像。</p>
          <div v-else class="attachments">
            <img v-for="(attachment, index) in attachments" :key="index" :src="attachment.url" :alt="attachment.alt" class="attachment-image" />
          </div>
        </div>
      </el-col>
    </el-row>
    <el-button type="primary" style="margin-left: 44%;" @click="goToHome">返回首页</el-button>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { ElRow, ElCol } from 'element-plus'
import { useRouter } from 'vue-router'
import { findingCounts, useBuildingInspection } from '@/store/buildingInspection'

const router = useRouter()
const goToHome = () => router.push('/home')
const inspection = useBuildingInspection()
const reportDate = computed(() => inspection.latestDate || '未登记')
const inspectionOverview = '汇总已导入的无人机建筑巡检成果。'
const inspectionIssues = computed(() => inspection.findings.length
  ? findingCounts(inspection.findings, 'category').map(item => item.name + ' ' + item.value + ' 条')
  : ['暂无建筑识别成果'])
const conclusionAndRecommendations = computed(() => inspection.findings.length
  ? '现有 ' + inspection.pendingCount + ' 条线索待现场核查。'
  : '导入成果后可查看分类和核查统计。')
const attachments = computed(() => inspection.findings.filter(item => item.image).slice(0, 4)
  .map(item => ({ url: item.image, alt: item.category })))
</script>

<style scoped>
.drone-inspection-report {
  padding: 20px;
  font-family: 'Arial', sans-serif;
  max-width: 800px;
  margin: auto;
  background: #fff;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
}

.report-header {
  border-bottom: 1px solid #eee;
  padding-bottom: 10px;
  text-align: center;
}

.report-header h2 {
  margin: 0 0 10px;
}

.report-date {
  font-size: 0.9em;
  color: #666;
}

.report-content {
  margin-top: 20px;
}

.report-content h3 {
  color: #333;
  border-bottom: 1px solid #eee;
  padding-bottom: 8px;
  margin-top: 30px;
}

.report-content p,
.report-content ul {
  font-size: 1em;
  line-height: 1.6;
  color: #333;
}

.attachments {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-around;
  margin-top: 20px;
}

.attachment-image {
  width: 49%;
  max-width: 300px;
  height: auto;
  margin: 10px 0;
  border: 1px solid #ddd;
  padding: 5px;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .attachments .attachment-image {
    width: 100%;
  }
}

.report-footer {
  margin-top: 40px;
  padding-top: 20px;
  border-top: 1px solid #eee;
  font-size: 0.9em;
  color: #666;
  text-align: right;
}
</style>
