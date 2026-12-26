<template>
    <div class="video-manager">
      <!-- 面包屑导航 -->
      <el-breadcrumb separator-class="el-icon-arrow-right" style="margin-bottom: 20px">
        <el-breadcrumb-item :to="{ path: '/' }">首页</el-breadcrumb-item>
        <el-breadcrumb-item v-if="currentLevel >= 1">日期列表</el-breadcrumb-item>
        <el-breadcrumb-item v-if="currentLevel >= 2">{{ currentDate }}</el-breadcrumb-item>
        <el-breadcrumb-item v-if="currentLevel >= 3">{{ currentTimeRange }}</el-breadcrumb-item>
        <el-breadcrumb-item v-if="currentLevel >= 4">{{ currentCategory }}</el-breadcrumb-item>
      </el-breadcrumb>
  
      <!-- 加载状态 -->
      <div v-if="isLoading" class="loading-mask">
        <el-spinner type="circular" size="40"></el-spinner>
        <p>正在加载数据...</p>
      </div>
  
      <!-- 全局错误提示 -->
      <el-alert
        v-if="errorMessage"
        :title="errorMessage"
        type="error"
        show-icon
        closable
        :duration="5000"
        @close="errorMessage = ''"
      ></el-alert>
  
      <!-- 第一级：日期列表 -->
      <div v-show="currentLevel === 1">
        <el-card>
          <el-table
            :data="dateFolders"
            @row-click="handleDateClick"
            stripe
            highlight-current-row
          >
            <el-table-column prop="date" label="日期" ></el-table-column>
            <!-- <el-table-column label="时间区间数" width="120">
              <template #default="scope">
                {{ scope.row.timeFolderCount }} 个
              </template>
            </el-table-column> -->
          </el-table>
          
          <!-- 分页组件 -->
          <el-pagination
            v-if="totalDate > 0"
            @size-change="handleDateSizeChange"
            @current-change="handleDateCurrentChange"
            :current-page="currentDatePage"
            :page-sizes="[10, 20, 30]"
            :page-size="datePageSize"
            layout="total, sizes, prev, pager, next, jumper"
            :total="totalDate"
          ></el-pagination>
        </el-card>
      </div>
  
      <!-- 第二级：时间区间列表 -->
      <div v-show="currentLevel === 2">
        <el-card>
          <el-button @click="goBack" type="primary" >返回日期</el-button>
          <el-table
            :data="timeFolders"
            @row-click="handleTimeClick"
            stripe
            highlight-current-row
          >
            <el-table-column prop="timeRange" label="时间范围" width="180"></el-table-column>
            <el-table-column label="原视频" width="100">
              <template #default="scope">
                {{ scope.row.originalCount }} 个
              </template>
            </el-table-column>
            <el-table-column label="识别视频" width="100">
              <template #default="scope">
                {{ scope.row.recognizedCount }} 个
              </template>
            </el-table-column>
            <el-table-column label="图片" >
              <template #default="scope">
                {{ scope.row.imageCount }} 个
              </template>
            </el-table-column>
          </el-table>
          
          <!-- 分页组件 -->
          <el-pagination
            v-if="totalTime > 0"
            @size-change="handleTimeSizeChange"
            @current-change="handleTimeCurrentChange"
            :current-page="currentTimePage"
            :page-sizes="[10, 20, 30]"
            :page-size="timePageSize"
            layout="total, sizes, prev, pager, next, jumper"
            :total="totalTime"
          ></el-pagination>
        </el-card>
      </div>
  
      <!-- 第三级：文件类别列表 -->
      <div v-show="currentLevel === 3">
        <el-card>
          <el-button @click="goBack" type="primary" >返回时间区间</el-button>
          <el-table
            :data="categories"
            @row-click="handleCategoryClick"
            stripe
            highlight-current-row
          >
            <el-table-column prop="name" label="类别" width="150"></el-table-column>
            <el-table-column label="数量" >
              <template #default="scope">
                {{ scope.row.count }} 个
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </div>
  
      <!-- 第四级：文件列表 -->
      <div v-show="currentLevel === 4">
        <el-card>
          <el-button @click="goBack" type="primary" >返回文件类别</el-button>
          <el-table
            :data="files"
            stripe
          >
            <el-table-column prop="name" label="文件名" width="1000"></el-table-column>
            <el-table-column label="操作" >
              <template #default="scope">
                <el-button
                  type="danger"
                  @click="deleteFile(scope.row)"
                  size="small"
                  >删除</el-button
                >
                <el-button
                  type="primary"
                  @click="openFileInNewWindow(scope.row)"
                  size="small"
                  >播放/查看</el-button
                >
              </template>
            </el-table-column>
          </el-table>
          
          <!-- 分页组件 -->
          <el-pagination
            v-if="totalFiles > 0"
            @size-change="handleFileSizeChange"
            @current-change="handleFileCurrentChange"
            :current-page="currentFilePage"
            :page-sizes="[10, 20, 30]"
            :page-size="filePageSize"
            layout="total, sizes, prev, pager, next, jumper"
            :total="totalFiles"
          >
        </el-pagination>
        </el-card>
      </div>
    </div>
  </template>
  
  <script setup>
  import { ref, onMounted } from 'vue';
  import axios from 'axios';
  import { ElMessage, ElMessageBox } from 'element-plus';
  
  // 状态管理
  const currentLevel = ref(1);
  const dateFolders = ref([]);
  const timeFolders = ref([]);
  const categories = ref([]);
  const files = ref([]);
  const isLoading = ref(false);
  const errorMessage = ref('');
  
  // 当前路径
  const currentDate = ref('');
  const currentTimeRange = ref('');
  const currentCategory = ref(''); // 确保为字符串类型
  
  // 分页状态
  const currentDatePage = ref(1);
  const datePageSize = ref(10);
  const totalDate = ref(0);
  
  const currentTimePage = ref(1);
  const timePageSize = ref(10);
  const totalTime = ref(0);
  
  const currentFilePage = ref(1);
  const filePageSize = ref(10);
  const totalFiles = ref(0);
  
  // API 配置
  const API_URL = 'http://localhost:8004/api4';
  
  // 获取日期列表
  const fetchDateFolders = async () => {
    isLoading.value = true;
    try {
      const res = await axios.get(`${API_URL}/date-folders`, {
        params: { page: currentDatePage.value, page_size: datePageSize.value }
      });
      console.log('响应数据:', res.data);
      dateFolders.value = res.data.data.map(item => ({
        date: item.date,
        timeFolderCount: item.time_folder_count
      }));
      totalDate.value = res.data.total;
  
    } catch (err) {
      errorMessage.value = '获取日期列表失败';
      // ElMessage.error('获取日期列表失败');
      console.error('请求错误:', err); // 打印错误信息
    } finally {
      isLoading.value = false;
  
    }
  };
  
  // 获取时间区间列表
  const fetchTimeFolders = async (date) => {
    isLoading.value = true;
    try {
      const res = await axios.get(`${API_URL}/time-folders/${date}`, {
        params: { page: currentTimePage.value, page_size: timePageSize.value }
      });
      timeFolders.value = res.data.data.map(item => ({
        timeRange: item.time_range,
        originalCount: item.original_count,
        recognizedCount: item.recognized_count,
        imageCount: item.image_count
      }));
      totalTime.value = res.data.total;
    } catch (err) {
      errorMessage.value = '获取时间区间失败';
      ElMessage.error('获取时间区间失败');
    } finally {
      isLoading.value = false;
    }
  };
  
  // 获取文件类别
  const fetchCategories = async (date, timeRange) => {
    isLoading.value = true;
    try {
      const [originalRes, recognizedRes, imageRes] = await Promise.all([
        axios.get(`${API_URL}/files/${date}/${timeRange}/原视频/count`),
        axios.get(`${API_URL}/files/${date}/${timeRange}/识别视频/count`),
        axios.get(`${API_URL}/files/${date}/${timeRange}/关键帧图片/count`)
      ]);
      categories.value = [
        { name: '原视频', count: originalRes.data.count },
        { name: '识别视频', count: recognizedRes.data.count },
        { name: '关键帧图片', count: imageRes.data.count }
      ];
    } catch (err) {
      errorMessage.value = '获取文件类别失败';
      console.log('获取文件类别失败');
      
    } finally {
      isLoading.value = false;
    }
  };
  // 获取文件列表
  const fetchFiles = async (date, timeRange, category) => {
    isLoading.value = true;
    try {
      const res = await axios.get(`${API_URL}/files/${date}/${timeRange}/${category}`, {
        params: { page: currentFilePage.value, page_size: filePageSize.value }
      });
      files.value = res.data.data;
      totalFiles.value = res.data.total;
    } catch (err) {
      errorMessage.value = '获取文件列表失败';
      ElMessage.error('获取文件列表失败');
    } finally {
      isLoading.value = false;
    }
  };
  
  // 层级切换事件
  const handleDateClick = (item) => {
    currentLevel.value = 2;
    currentDate.value = item.date;
    currentTimePage.value = 1;
    fetchTimeFolders(item.date);
  };
  
  const handleTimeClick = (item) => {
    currentLevel.value = 3;
    currentTimeRange.value = item.timeRange;
    fetchCategories(currentDate.value, item.timeRange);
  };
  
  const handleCategoryClick = (item) => {
    currentLevel.value = 4;
    currentCategory.value = item.name; // 存储类别名称字符串
    currentFilePage.value = 1;
    fetchFiles(currentDate.value, currentTimeRange.value, item.name);
  };
  
  const goBack = () => {
    currentLevel.value -= 1;
    // if (currentLevel.value === 3) currentTimeRange.value = '';
    // if (currentLevel.value === 2) currentDate.value = '';
    // if (currentLevel.value === 1) categories.value = [];
    // currentCategory.value = ''; // 重置类别
  };
  
  // 文件操作
  const deleteFile = async (file) => {
    await ElMessageBox.confirm('确定删除此文件？', '警告', { type: 'warning' });
    try {
      const encodedCategory = encodeURIComponent(currentCategory.value);
      await axios.delete(
        // 添加斜杠结尾
        `${API_URL}/delete-file/${currentDate.value}/${currentTimeRange.value}/${encodedCategory}/${file.name}/`
      );
      ElMessage.success('删除成功');
      fetchFiles(currentDate.value, currentTimeRange.value, currentCategory.value);
    } catch (err) {
      const errorMsg = err.response?.data?.error || '删除失败，请联系管理员';
      ElMessage.error(`删除失败：${errorMsg}`);
      console.error('后端错误详情:', err.response?.data);
    }
  };
  
  // 新窗口打开文件
  const openFileInNewWindow = (file) => {
    if (!file.url) {
      ElMessage.error('文件地址无效');
      return;
    }
    window.open(file.url, '_blank');
  };
//   const openFileInNewWindow = (file) => {
//   if (!file.url) {
//     ElMessage.error('文件地址无效');
//     return;
//   }

//   let playUrl = file.url;

//   if (file.name.toLowerCase().endsWith('.mp4')) {
//     try {
//       const url = new URL(file.url);
//       const newPath = url.pathname.replace('/media/', '/stream/');
//       playUrl = `http://localhost:8004${newPath}`;
//     } catch (e) {
//       console.error('URL 处理失败:', e);
//     }
//   }

//   window.open(playUrl, '_blank');
// };
  
  // 分页事件
  const handleDateSizeChange = (size) => {
    datePageSize.value = size;
    currentDatePage.value = 1;
    fetchDateFolders();
  };
  
  const handleDateCurrentChange = (page) => {
    currentDatePage.value = page;
    fetchDateFolders();
  };
  
  const handleTimeSizeChange = (size) => {
    timePageSize.value = size;
    currentTimePage.value = 1;
    fetchTimeFolders(currentDate.value);
  };
  
  const handleTimeCurrentChange = (page) => {
    currentTimePage.value = page;
    fetchTimeFolders(currentDate.value);
  };
  
  const handleFileSizeChange = (size) => {
    filePageSize.value = size;
    currentFilePage.value = 1;
    fetchFiles(currentDate.value, currentTimeRange.value, currentCategory.value);
  };
  
  const handleFileCurrentChange = (page) => {
    currentFilePage.value = page;
    fetchFiles(currentDate.value, currentTimeRange.value, currentCategory.value);
  };
  
  // 初始化
  onMounted(() => {
    fetchDateFolders();
    
  });
  </script>
  
  <style scoped>
  .video-manager {
    padding: 20px;
    width: 100%;
    height: 100%;
    background: #f5f7fa;
  }
  
  .loading-mask {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: rgba(255,255,255,0.9);
    display: flex;
    justify-content: center;
    align-items: center;
    z-index: 999;
  }
  
  .el-card {
    background: white;
    border-radius: 8px;
    /* height: 550px; */
    box-shadow: 0 2px 12px rgba(0,0,0,0.05);
    margin-top: 20px;
  }
  
  .el-table {
    margin-top: 15px;
    height: 400px;
  }
  
  .el-pagination {
    margin-top: 50px;
    text-align: right;
  }
  
  </style>