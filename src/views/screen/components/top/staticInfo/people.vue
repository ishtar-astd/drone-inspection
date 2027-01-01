<script setup lang="ts">
import { ref } from 'vue'
import { ElRow, ElCol, ElIconEdit, ElIconDelete } from 'element-plus'
import { useRouter } from 'vue-router'
const router = useRouter()
const goToHome = () => {
  router.push('/home')
}
// 报告日期
const reportDate = ref(new Date().toISOString().split('T')[0]);

// 巡检概览
const inspectionOverview = ref('本次巡检覆盖了城市主要街道和公共区域，重点关注了人流量的状况。');

// 巡检发现的问题列表
const inspectionIssues = ref([
  '在道路核心处发现交通拥堵。',
  '部分道路两旁的照明设施需要维修。',
  '出现逆向，行人行走在机动车道上'
]);

// 结论与建议
const conclusionAndRecommendations = ref('根据巡检结果，建议加强道路核心处的交通管理，快速安排专人维修公共区域的照明设施，并加强拥堵时段人员行为监管。');

// 附加图片或视频的URL列表
const attachments = [
  { url: '/mock/images/02.png', alt: '交通拥堵' },
  { url: '/mock/images/01.png', alt: '照明设施损坏' },
  // 更多附件...
];
</script>
<template>
    <div class="drone-inspection-report">
      <el-row :gutter="20">
        <el-col :lg="24" :xs="24">
          <div class="report-header">
            <h1 style="font-size: 18px;margin: 5px;font-weight: bold;"><el-icon><Document /></el-icon>无人机巡检简报</h1>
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
            <div class="attachments">
              <img v-for="(attachment, index) in attachments" :key="index" :src="attachment.url" alt="附件" class="attachment-image" />
            </div>
          </div>
        </el-col>
      </el-row>
      <el-button type="primary" style="margin-left: 44%;" @click="goToHome">返回首页</el-button>
    </div>
  </template>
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