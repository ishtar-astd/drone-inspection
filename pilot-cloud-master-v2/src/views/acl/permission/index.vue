<template>
  <div class="drone-route-container">
    <!-- 航线列表 -->
    <el-table
      v-loading="loading"
      :data="pageData"
      style="width: 100%"
      @selection-change="handleSelectionChange"
    >
      <el-table-column label="文件名" prop="file_name" width="200"></el-table-column>
      <el-table-column label="文件路径" prop="filePath" show-overflow-tooltip>
        <!-- 显示为普通文本 -->
        <template #default="{ row }">
          {{ row.filePath }}
        </template>
      </el-table-column>
      <el-table-column label="文件格式" prop="fileFormat" width="100">
        <template #default="{ row }">
          <span>{{ getFileFormat(row.file_name) }}</span>
        </template>
      </el-table-column>
      <el-table-column label="设备" prop="device_type" width="128"></el-table-column>
      <el-table-column label="相机" prop="camera_type" width="110"></el-table-column>
      <el-table-column label="是否原图" prop="isOriginal" width="100">
        <template #default="{ row }">
          <el-tag>{{ row.isOriginal ? '是' : '否' }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="创建时间" prop="created_at" width="180"></el-table-column>
      <el-table-column label="操作" fixed="right" width="120">
        <template #default="scope">
          <el-button type="primary" size="small" @click="handleDownload(scope.row.file_name)">
            下载
          </el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue';
import { ElMessage } from 'element-plus';
import axios from 'axios';
import { getImageUrl } from '@/api/detected/detectedAPI'

const pageData = ref([]);
const loading = ref(false);

// 获取文件格式
const getFileFormat = (fileName: string) => {
  const parts = fileName.split('.');
  return parts[parts.length - 1];
};

// 获取数据
const fetchData = async () => {
  loading.value = true;
  try {
    const response = await axios.get('http://127.0.0.1:8004/filePaths');
    if (response.data && Array.isArray(response.data)) {
      pageData.value = response.data.map((item: any) => ({
        ...item,
        filePath: `${item.bucket}/${item.directory_name}/${item.file_name}`, // 构造文件路径
        fileFormat: getFileFormat(item.file_name), // 提取文件格式
        device_type: item.device_type, // 设备类型
        camera_type: item.camera_type, // 相机类型
        isOriginal: true, // 假设所有文件都是原图
        created_at: new Date(item.created_at).toLocaleString(), // 格式化创建时间
      }));
    } else {
      ElMessage.error('获取数据失败，返回格式不正确');
    }
  } catch (error) {
    ElMessage.error('获取数据失败，请检查接口地址是否正确');
    console.error('Error fetching data:', error);
  } finally {
    loading.value = false;
  }
};

// 处理下载
const handleDownload = (fileName: string) => {
  const bucket_name = 'cloud'
  const file_path = 'detected/'+fileName
  getImageUrl(bucket_name,file_path).then((res) => {
    if (res) {
      window.open(res.url, '_blank');
      ElMessage.success('文件下载成功');
    } else {
      ElMessage.error('文件路径无效');
    }
  }).catch((error) => {
    ElMessage.error('文件下载失败');
    console.error('Error downloading file:', error);
  });

};

// 加载数据
onMounted(fetchData);
</script>

<style scoped>
.drone-route-container {
  opacity: 0.95;
  min-height: 100%;
  padding: 0;
}
</style>