<script setup lang="ts">
import { reactive, ref, defineOptions, onMounted, watch } from 'vue';
import axios from 'axios';
import { useRouter } from 'vue-router';
import type { ComponentSize } from 'element-plus';
import { ElForm, ElInput, ElButton, ElDrawer, ElTable, ElTableColumn, ElDatePicker, ElMessage } from 'element-plus';
import useKmlPointListStore from '@/store/pointFromKml/kmlPointList';
import { getKmlFromKmz, getPointListFromKml } from "@/api/pilotRouter/kmzkmlAPI";
import { ipConfig } from '@/types/ip_sn';

const kmlPointListStore = useKmlPointListStore();

defineOptions({
  name: "DroneRoute",
  inheritAttrs: false,
});

// ==================== 表单与分页相关 ====================
const queryFormRef = ref(ElForm);
const routeFormRef = ref(ElForm);

const loading = ref(false);
const removeIds = ref([]);

const queryParams = ref({
  pageNum: 1,
  pageSize: 10,
  keywords: '',
});

const size = ref<ComponentSize>('default');
const background = ref(false);
const disabled = ref(false);

// ==================== 数据存储 ====================
// 这里直接使用从 MinIO 获取的文件列表
const mockDroneRoutes = ref([]); // 存储从MinIO获取的文件列表
const pageData = ref(mockDroneRoutes.value); // 显示的数据
const total = ref(0); // 总数

// ==================== 对话框 ====================
const dialog = reactive({
  visible: false,
  title: "",
});

const formData = reactive({
  id: undefined,
  name: '',
  description: '',
  createTime: '',
});

const rules = reactive({
  name: [{ required: true, message: "航线名称不能为空", trigger: "blur" }],
  description: [{ required: true, message: "描述不能为空", trigger: "blur" }],
  createTime: [{ required: true, message: "创建时间不能为空", trigger: "change" }],
});

// ==================== 核心方法 ====================

// 从 MinIO 后端获取文件列表
const fetchMinioFiles = async () => {
  try {
    const response = await axios.get('http://127.0.0.1:9000/cloud/historyWayline'); // 替换为你后端实际的API路径
    if (response.data.success && Array.isArray(response.data.data)) {
      // 将 MinIO 的文件对象转换为你的航线路由格式
      const convertedList = response.data.data.map((file: any) => ({
        id: file.name, // 使用文件名作为ID
        name: file.name.split('.')[0], // 去掉扩展名作为名称
        line: file.name, // 文件名作为航线数据
        lineType: file.name.split('.').pop(), // 扩展名作为类型
        description: `来自MinIO的${file.name}文件`, // 可根据需要调整
        createTime: file.lastModified, // 使用最后修改时间
        path: file.name, // 用于后续处理
      }));
      mockDroneRoutes.value = convertedList;
      pageData.value = convertedList;
      total.value = convertedList.length;
    } else {
      ElMessage.error('获取MinIO文件列表失败');
      mockDroneRoutes.value = [];
      pageData.value = [];
      total.value = 0;
    }
  } catch (error) {
    console.error('Error fetching MinIO files:', error);
    ElMessage.error('连接MinIO服务失败，请检查网络或后端配置');
    mockDroneRoutes.value = [];
    pageData.value = [];
    total.value = 0;
  }
};

// 查询航线列表
function handleQuery() {
  loading.value = true;
  fetchMinioFiles().finally(() => {
    loading.value = false;
  });
}

// 重置查询
function handleResetQuery() {
  queryFormRef.value.resetFields();
  queryParams.pageNum = 1;
  queryParams.keywords = '';
  handleQuery();
}

// 行复选框选中记录选中ID集合
function handleSelectionChange(selection: any[]) {
  removeIds.value = selection.map(item => item.id);
}

// 打开弹窗
function handleOpenDialog(id: any) {
  dialog.visible = true;
  if (id) {
    dialog.title = "编辑航线";
    // 模拟获取航线数据 - 实际上可能不需要编辑，因为文件在MinIO
    const route = mockDroneRoutes.value.find(r => r.id === id);
    Object.assign(formData, { ...route });
  } else {
    dialog.title = "新增航线";
    formData.id = undefined;
    formData.name = '';
    formData.description = '';
    formData.createTime = '';
  }
}

// 关闭弹窗
function handleCloseDialog() {
  dialog.visible = false;
  routeFormRef.value.resetFields();
  routeFormRef.value.clearValidate();
}

// 表单提交 (可以保留，但实际编辑文件在MinIO中可能不常用)
// function handleSubmit() {
//   routeFormRef.value.validate((valid) => {
//     if (valid) {
//       // 由于文件在MinIO，这里可能只是更新数据库元数据，而不是文件本身
//       // 这里简化处理，只更新本地状态
//       const index = mockDroneRoutes.value.findIndex(r => r.id === formData.id);
//       if (index > -1) {
//         mockDroneRoutes.value[index] = { ...formData };
//       } else {
//         formData.id = Date.now(); // 生成新ID
//         mockDroneRoutes.value.unshift(formData);
//       }
//       ElMessage.success("保存成功");
//       handleCloseDialog();
//     }
//   });
// }

// 删除航线 (从本地列表删除，实际删除需调用后端API)
function handleDelete(id: string) {
  // 这里只是从前端列表移除，实际删除文件需要调用后端API
  mockDroneRoutes.value = mockDroneRoutes.value.filter(route => route.id !== id);
  pageData.value = mockDroneRoutes.value;
  total.value = mockDroneRoutes.value.length;
  ElMessage.success("删除成功");
}

const handleSizeChange = (val: number) => {
  console.log(`${val} items per page`);
};
const handleCurrentChange = (val: number) => {
  console.log(`current page: ${val}`);
};

// 航线下载 (使用后端提供的预签名URL)
const handleDownload = async (fileName: string) => {
  try {
    // 调用后端API获取该文件的预签名下载URL
    const presignResponse = await axios.get(`http://127.0.0.1:9000/api/file/${encodeURIComponent(fileName)}`);
    if (presignResponse.data.success && presignResponse.data.url) {
      const downloadUrl = presignResponse.data.url;
      
      // 创建隐藏链接触发下载
      const link = document.createElement('a');
      link.href = downloadUrl;
      link.download = fileName; // 设置下载的文件名
      link.target = '_blank';
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      
      ElMessage.success(`${fileName} 下载成功`);
    } else {
      ElMessage.error('获取下载链接失败');
    }
  } catch (error) {
    console.error('Error downloading file:', error);
    ElMessage.error('下载失败');
  }
};

// 航线预览 (使用后端提供的预签名URL)
const handleDiscover = async (filePath: string) => {
  try {
    // 获取预签名URL
    const presignResponse = await axios.get(`http://127.0.0.1:9000/api/file/${encodeURIComponent(filePath)}`);
    if (presignResponse.data.success && presignResponse.data.url) {
      const previewUrl = presignResponse.data.url;
      
      // 在新窗口打开预览
      window.open(previewUrl, '_blank', 'width=1000,height=800');
      
      // 如果是kml文件，也可以先解析再跳转
      const ext = filePath.split('.').pop()?.toLowerCase();
      if (ext === 'kml' || ext === 'kmz') {
        // 你可以在这里调用 getPointListFromKml 或其他逻辑来处理
        // kmlPointListStore.getCorrectedArray(pointlist.value);
        // router.push({ path: '/preview' });
      }
      
      ElMessage.success("预览已打开");
    } else {
      ElMessage.error('获取预览链接失败');
    }
  } catch (error) {
    console.error('Error previewing file:', error);
    ElMessage.error('预览失败');
  }
};

// ==================== kmz/kml 处理部分 (保持不变，但逻辑可优化) ====================

// pcAdmin workspace_id
const workspace_id = "e3dea0f5-37f2-4d79-ae58-490af3228069" as string;

// 用于操作input元素
let kmzFolderInput = ref(null);
let kmlFolderInput = ref(null);

// 定义响应式变量来存储文件列表和选择的文件夹路径
const files = ref([]);
const selectedFolderPath = ref('');
const baseURL = "C:/Users/wyk31/Desktop/waylines/pointRouter/";
let pointlist = ref([]);

// kmz解压kml
const fromKmzToKml = async () => {
  promptFolderSelection(kmzFolderInput);
  const path = await new Promise((resolve) => {
    kmzFolderInput.value?.addEventListener('change', (event) => {
      resolve(handleFolderSelect(event));
    });
  });
  console.log(`fromKmzToKml: ${path}`);
  try {
    await axios.post(`http://${ipConfig.ip}:6789/workspaces/${workspace_id}/waylines/kmzKml`, {"path": path}, {
      headers: {
        'Content-Type': 'application/json',
        'x-auth-token': (localStorage.getItem('x-auth-token') || ''),
      },
    });
    ElMessage.success("kmz解压kml成功");
  } catch (error) {
    console.error('Error fetching data:', error);
    ElMessage.error('Failed to fetch data');
  }
};

// kml提取航点
const getPointFromKml = async () => {
  promptFolderSelection(kmlFolderInput);
  const path = await new Promise((resolve) => {
    kmlFolderInput.value?.addEventListener('change', (event) => {
      resolve(handleFolderSelect(event));
    });
  });
  console.log(`getPointFromKml: ${path}`);
  try {
    const response = await axios.post(`http://${ipConfig.ip}:6789/workspaces/${workspace_id}/waylines/pointList`, {path: path}, {
      headers: {
        'Content-Type': 'application/json',
        'x-auth-token': (localStorage.getItem('x-auth-token') || ''),
      },
    });

    pointlist.value = response.data;
    console.log(pointlist.value);
    kmlPointListStore.getCorrectedArray(pointlist.value);
    ElMessage.success("kml提取航点成功");
    if(pointlist.value){
      router.push({ path: '/preview' });
    }
  } catch (error) {
    console.error('Error fetching data:', error);
    ElMessage.error('Failed to fetch data');
  }
};

// 触发文件夹选择的方法
const promptFolderSelection = (folderInput) => {
  if (folderInput.value) {
    folderInput.value.click();
  } else {
    console.error('folderInput 未正确引用');
  }
};

// 处理文件夹选择事件的方法
const handleFolderSelect = event => {
  const selectedFiles = Array.from(event.target.files);
  selectedFolderPath.value = getRootPath(selectedFiles);
  return selectedFolderPath.value;
};

// 获取文件夹根路径的方法
const getRootPath = (files) => {
  if (files.length === 0) {
    return '';
  }
  const firstFile = files[0];
  const firstFileRelativePath = firstFile.webkitRelativePath;
  return baseURL + firstFileRelativePath;
};

// ==================== 生命周期钩子 ====================
onMounted(async () => {
  // 页面加载时获取MinIO文件列表
  await fetchMinioFiles();
  // 其他初始化...
});
</script>

<template>
  <div class="drone-route-container">
    <el-row :gutter="20">
      <!-- 搜索表单 -->
      <el-col :lg="24" :xs="24">
        <div class="search-container">
          <el-form ref="queryFormRef" :model="queryParams" :inline="true">
            <el-form-item prop="keywords">
              <el-input v-model="queryParams.keywords" placeholder="航线名称/描述" clearable style="width: 200px;"
                @keyup.enter="handleQuery" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleQuery">
                <i-ep-search />
                搜索
              </el-button>
              <el-button @click="handleResetQuery">
                <i-ep-refresh />
                重置
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-col>

      <!-- 航线列表 -->
      <el-col :lg="24" :xs="24">
        <el-card shadow="never" class="table-container">
          <template #header>
            <div class="flex-x-between">
              <div>
                <el-button type="success" @click="handleOpenDialog(id)">
                  <i-ep-plus />
                  新增航线
                </el-button>
              </div>
              <div style="margin-left: 70%;">
                <el-button type="primary" @click="fromKmzToKml()">
                  <input type="file" ref="kmzFolderInput" id="fileImage" name="fileImage" webkitdirectory style="display: none"
                    @change="handleFolderSelect" />
                  解压kmz航线
                </el-button>
              </div>
              <div>
                <el-button type="primary" @click="getPointFromKml()">
                  <input type="file" ref="kmlFolderInput" id="fileImage" name="fileImage" webkitdirectory style="display: none"
                    @change="handleFolderSelect" />
                  kml提取航点并预览
                </el-button>
              </div>
            </div>
          </template>

          <el-table v-loading="loading" :data="pageData" @selection-change="handleSelectionChange">
            <el-table-column type="selection" width="50" text-align="center" />
            <el-table-column key="id" label="编号" text-align="center" prop="id" width="80" />
            <el-table-column key="name" label="航线名称" text-align="center" prop="name" width="140" />
            <el-table-column label="航线数据" text-align="center" prop="line" />
            <el-table-column label="航线类型" text-align="center" prop="lineType" width="100" />
            <el-table-column label="描述" text-align="center" prop="description" width="350" />
            <el-table-column label="创建时间" text-align="center" prop="createTime" width="180" />
            <el-table-column label="操作" fixed="right" width="220">
              <template #default="scope">
                <el-button type="info" size="small" link @click="handleOpenDialog(scope.row.id)">
                  <i-ep-edit />
                  编辑
                </el-button>
                <el-button type="danger" link size="small" @click="handleDelete(scope.row.id)">
                  <i-ep-delete />
                  删除
                </el-button>
                <el-button type="primary" link size="small" @click="handleDownload(scope.row.name)">
                  <i-ep-upload />
                  下载
                </el-button>
                <el-button type="primary" link size="small" @click="handleDiscover(scope.row.path)">
                  <i-ep-upload />
                  预览
                </el-button>
              </template>
            </el-table-column>
          </el-table>

          <!-- 分页器 (如果总条数大于pageSize，则显示) -->
          <el-pagination v-if="total > 0" :total="total" :hide-on-single-page="true"
            layout="prev, pager, next,jumper" :background="background" :disabled="disabled"
            :page-size="10"
            :current-page="queryParams.pageNum"
            @size-change="handleSizeChange"
            @current-change="handleCurrentChange" />
        </el-card>
      </el-col>
    </el-row>

    <!-- 航线表单弹窗 -->
    <el-drawer v-model="dialog.visible" :title="dialog.title" append-to-body @close="handleCloseDialog">
      <el-form ref="routeFormRef" :model="formData" :rules="rules" label-width="100px">
        <el-form-item label="航线名称" prop="name">
          <el-input v-model="formData.name" :readonly="!!formData.id" placeholder="请输入航线名称" />
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input type="textarea" v-model="formData.description" placeholder="请输入航线描述" />
        </el-form-item>

        <el-form-item label="创建时间" prop="createTime">
          <el-date-picker v-model="formData.createTime" type="date" placeholder="选择日期" />
        </el-form-item>
      </el-form>

      <template #footer>
        <div class="dialog-footer">
          <el-button type="primary" @click="handleSubmit">确 定</el-button>
          <el-button @click="handleCloseDialog">取 消</el-button>
        </div>
      </template>
    </el-drawer>
  </div>
</template>

<style scoped>
.drone-route-container {
  padding: 10px;
}

.search-container {
  margin-bottom: 0px;
}

.table-container {
  margin-top: 0px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  padding: 10px;
}

.flex-x-between {
  display: flex;
  justify-content: space-between;
}
</style>