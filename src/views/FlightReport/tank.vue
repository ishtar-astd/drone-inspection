<template>
  <div class="command-view mission-page inspection-report">
    <header class="command-page-heading"><ThemeDrawing/><h1>无人机战车坦克航线报告</h1></header>
    <section class="command-panel report-header">
      <h2>巡检基本信息</h2>
      <p style="margin: 2px; font-weight: bold;">巡检日期：{{ inspectionDate }}</p>
      <p style="margin: 2px; font-weight: bold;">巡检人员：{{ inspectorName }}</p>
      <p style="margin: 2px; font-weight: bold;">巡检地点：{{ inspectionLocation }}</p>
    </section>

    <section class="command-panel inspection-details">
      <h2>巡检项目</h2>
      <ul>
        <li v-for="item in inspectionItems" :key="item.id">
          {{ item.name }}
        </li>
      </ul>
    </section>

    <section class="command-panel inspection-commands">
      <h2>巡检命令</h2>
      <ul>
        <li v-for="command in inspectionCommands" :key="command.id">
          {{ command.description }}
        </li>
      </ul>
    </section>

    <section class="command-panel inspection-examples">
      <h2>巡检范例</h2>
      <div class="example-images">
        <div v-for="example in inspectionExamples" :key="example.id" class="example-image">
          <img :src="example.image" alt="巡检范例" style="width: 250px;" />
          <p class="example-title">{{ example.description }}</p>
        </div>
      </div>
    </section>

    <section class="command-panel inspection-results">
      <h2>巡检结果</h2>
      <table>
        <thead>
          <tr>
            <th>项目</th>
            <th>状态</th>
            <th>备注</th>
            <th>操作</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="result in inspectionResults" :key="result.id">
            <td>{{ result.item }}</td>
            <td>
              <span v-if="!result.editing">{{ result.status }}</span>
              <input v-else type="text" v-model="result.status" />
            </td>
            <td>
              <span v-if="!result.editing">{{ result.remarks }}</span>
              <input v-else type="text" v-model="result.remarks" />
            </td>
            <td>
              <button v-if="!result.editing" @click="edit(result)">编辑</button>
              <button v-else @click="save(result)">保存</button>
            </td>
          </tr>
        </tbody>
      </table>
    </section>

    <section class="command-panel conclusion">
      <h2>结论</h2>
      <p>{{ conclusion }}</p>
    </section>

    <el-button type="primary" @click="goToHome">返回首页</el-button>
  </div>
</template>

<script setup>
import ThemeDrawing from '@/components/ThemeDrawing.vue'
import { ref } from 'vue';
import { useRouter } from 'vue-router';
const router = useRouter();
const goToHome = () => {
  router.push('/home');
};  
const time = new Date();

const inspectionDate = ref('');
inspectionDate.value = time.toISOString().split('T')[0];
const inspectorName = ref('zhangjl');
const inspectionLocation = ref('军事训练区域');

const inspectionItems = ref([
  { id: 1, name: '战车数量' },
  { id: 2, name: '坦克数量' },
  { id: 3, name: '装备状态' },
  // ...其他巡检项目
]);

const inspectionCommands = ref([
  { id: 1, description: '使用 OpenCV 识别战车数量' },
  { id: 2, description: '使用 OpenCV 识别坦克数量' },
  { id: 3, description: '检查装备状态' },
  // ...其他巡检命令
]);

const inspectionExamples = ref([
  { id: 1, image: '/mock/images/tank.png', description: '坦克识别示例' },
  { id: 2, image: '/mock/images/vehicle.png', description: '战车识别示例' },
  // ...其他巡检范例
]);

const inspectionResults = ref([
  { id: 1, item: '战车数量', status: '正常', remarks: '识别到战车 5 辆', editing: false },
  { id: 2, item: '坦克数量', status: '正常', remarks: '识别到坦克 3 辆', editing: false },
  { id: 3, item: '装备状态', status: '良好', remarks: '所有装备状态良好', editing: false },
  // ...其他巡检结果
]);

const conclusion = ref('本次巡检使用 OpenCV 识别技术，未发现异常情况，所有战车和坦克状态良好。');

const edit = (result) => {
  result.editing = true;
};

const save = (result) => {
  result.editing = false;
  // 这里可以添加保存逻辑，例如发送数据到服务器
};
</script>

<style scoped src="./inspection-report.css"></style>