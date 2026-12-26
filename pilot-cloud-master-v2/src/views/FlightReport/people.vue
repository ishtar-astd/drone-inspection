<template>
  <div class="inspection-report">
    <h1>低空巡检报告</h1>
    <section class="report-header">
      <h2>巡检基本信息</h2>
      <br />
      <p style="margin: 2px;font-weight: bold;">巡检日期：{{ inspectionDate }}</p>
      <p style="margin: 2px;font-weight: bold;">巡检人员：{{ inspectorName }}</p>
      <p style="margin: 2px;font-weight: bold;">巡检地点：{{ inspectionLocation }}</p>
      <br />
    </section>

    <section class="inspection-details">
      <h2>巡检项目</h2>
      <br />
      <ul>
        <li v-for="item in inspectionItems" :key="item.id">
          {{ item.name }}
        </li>
      </ul>
      <br />
    </section>

    <section class="inspection-commands">
      <h2>巡检命令</h2>
      <br />
      <ul>
        <li v-for="command in inspectionCommands" :key="command.id">
          {{ command.description }}
        </li>
      </ul>
      <br />
    </section>
    <section class="inspection-examples">
      <h2>巡检范例</h2>
      <br />
      <div class="example-images">
        <div v-for="example in inspectionExamples" :key="example.id" class="example-image">
          <img :src="example.image" alt="巡检范例" style="width: 250px;" />
          <p class="example-title">{{ example.description }}</p>
        </div>
      </div>
      <br />
    </section>
    <section class="inspection-results">
      <h2>巡检结果</h2>
      <br />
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
      <br />
    </section>
    <section class="conclusion">
      <h2>结论</h2>
      <br />
      <p>{{ conclusion }}</p>
      <br />
    </section>
    <el-button type="primary"  @click="goToHome">返回首页</el-button>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import {TimestampToDate} from '@/utils/times/timestampToDate';
const router = useRouter();
const goToHome = () => {
  router.push('/home');
};  
const time = new Date();

const inspectionDate = ref('');
inspectionDate.value = TimestampToDate(time);
const inspectorName = ref('wangyk');
const inspectionLocation = ref('东华理工主干道高峰期人员拥堵情况');

const inspectionItems = ref([
  { id: 1, name: '机动车道上人员' },
  { id: 2, name: '道路两旁人员数量' },
  { id: 3, name: '道路两旁车辆数量' },
  { id: 4, name: '道路两旁非机动车停放' },
  { id: 5, name: '公共设施' },
  // ...其他巡检项目
]);

const inspectionCommands = ref([
  { id: 1, description: '检查行人是否行走在非机动车道上' },
  { id: 2, description: '行人道行走占比' },
  { id: 3, description: '检查道路两旁车辆数量' },
  { id: 4, description: '检查道路两旁非机动车停放情况' },
  { id: 5, description: '检查公共设施是否完好' },
  // ...其他巡检命令
]);

const inspectionExamples = ref([
  { id: 1, image: '/mock/images/electronic.png', description: '线路外观示例' },
  // ...其他巡检范例
]);

const inspectionResults = ref([
  { id: 1, item: '人员情况', status: '正常', remarks: '无长期行走在机动车道上', editing: false },
  { id: 2, item: '车辆数量', status: '正常', remarks: '道路两旁车辆数量正常', editing: false },
  { id: 3, item: '非机动车停放', status: '正常', remarks: '道路两旁非机动车停放正常', editing: false },
  { id: 4, item: '公共设施', status: '正常', remarks: '公共设施完好', editing: false },
  // ...其他巡检结果
]);

const conclusion = ref('本次巡检未发现重大问题，交通运行状况良好。');

const edit = (result) => {
  result.editing = true;
};

const save = (result) => {
  result.editing = false;
  // 这里可以添加保存逻辑，例如发送数据到服务器
};
</script>

<style scoped>
.inspection-report {
  font-family: Arial, sans-serif;
  margin: 10px;
  margin-left: 160px;
  margin-right: 160px;
  padding: 20px;
  border: 1px solid #ccc;
  border-radius: 8px;
  height: 820px;
  overflow-y: auto;
}
.example-images {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-around;
  margin-top: 20px;
}
.example-image {
  text-align: center;
  margin: 10px;
}
.example-title {
  margin-top: 5px;
  font-size: 14px;
  color: #666;
}
.el-button{
  margin-left: 44%;
}
h1, h2 {
  color: #333;
}
h1{
  text-align: center;
  font-weight: bold;
  font-size: 33px;
}
h2{
  font-weight: bold;
  font-size: 20px;
}

ul {
  list-style-type: none;
  padding: 0;
}

li {
  padding: 5px 0;
}

table {
  width: 100%;
  border-collapse: collapse;
}

table, th, td {
  border: 1px solid #ccc;
}

th, td {
  padding: 10px;
  text-align: left;
}

th {
  background-color: #f2f2f2;
}

img {
  max-width: 100%;
  height: auto;
}
</style>