<script setup lang="ts">
import { reactive, ref, defineOptions, onMounted, watch } from 'vue';
import axios from 'axios';
import {useRouter} from 'vue-router';
import type { ComponentSize } from 'element-plus';
import { getKmlFromKmz ,getPointListFromKml } from "@/api/pilotRouter/kmzkmlAPI"
import { ElForm, ElInput, ElButton, ElDrawer, ElTable, ElTableColumn, ElDatePicker, ElMessage } from 'element-plus';
import useKmlPointListStore from '@/store/pointFromKml/kmlPointList'
import { getHistoryList } from '@/api/postgresql/historyAPI'
import { ipConfig } from '@/types/ip_sn';
const kmlPointListStore = useKmlPointListStore()
defineOptions({
  name: "DroneRoute",
  inheritAttrs: false,
});
// 请求的表单模板
const queryFormRef = ref(ElForm);
// 路由基础模板
const routeFormRef = ref(ElForm);

const loading = ref(false);
const removeIds = ref([]);
// const deptOptions = ref([]);
// const roleOptions = ref([]);
const queryParams = ref({
  pageNum: 1,
  pageSize: 10,
  keywords: '',
});
const size = ref<ComponentSize>('default');
const background = ref(false);
const disabled = ref(false);
// 模拟航线数据
const mockDroneRoutes = ref([])

const getList = async () => {
  try{
     await getHistoryList().then((res) => {
      const sortedRes = res.sort((a, b) => a.id - b.id);
      mockDroneRoutes.value = sortedRes;
     })
  }
  catch (error) {
    // 处理错误情况，例如打印错误信息或显示提示
    console.error('Error fetching data:', error);
    ElMessage.error('Failed to fetch data');
  }
}
console.log(mockDroneRoutes.value);
// 将模拟数据用于组件的初始加载
const pageData = ref(mockDroneRoutes);
const total = ref('mock',mockDroneRoutes.value);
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

// 查询航线列表
function handleQuery() {
  loading.value = true;
  getPage().then(data => {
    pageData.value = data.list;
    total.value = data.total;
  }).finally(() => {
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
function handleSelectionChange(selection:any[]) {
  removeIds.value = selection.map(item => item.id);
}

// 打开弹窗
function handleOpenDialog(id:any) {
  dialog.visible = true;
  if (id) {
    dialog.title = "编辑航线";
    // 模拟获取航线数据
    // const route = mockUserData.list.find(r => r.id === id);
    // Object.assign(formData, { ...route });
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

// 表单提交
// const handleSubmit = useThrottleFn(() => {
//   routeFormRef.value.validate((valid) => {
//     if (valid) {
//       const routeId = formData.id;
//       if (routeId) {
//         // 模拟更新航线
//         const index = pageData.value.findIndex(r => r.id === routeId);
//         pageData.value[index] = { ...formData };
//         ElMessage.success("修改航线成功");
//         handleCloseDialog();
//       } else {
//         // 模拟新增航线
//         formData.id = Date.now();
//         pageData.value.unshift(formData);
//         ElMessage.success("新增航线成功");
//         handleCloseDialog();
//       }
//     }
//   });
// }, 3000);

// 删除航线
function handleDelete(id: string) {
  // const index = pageData.value.findIndex(r => r.id === id);
  // pageData.value.splice(index, 1);
  ElMessage.success("删除成功");
}

const handleSizeChange = (val: number) => {
  console.log(`${val} items per page`)
}
const handleCurrentChange = (val: number) => {
  console.log(`current page: ${val}`)
}
// 航线下载
const handleDownload = (val: number) => {
  console.log(`download: ${val}`)
  ElMessage.success("下载成功");
}

// 实例化路由
const router = useRouter();

// 航线预览
const handleDiscover = async(path: string) => {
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
    // 处理错误情况，例如打印错误信息或显示提示
    console.error('Error fetching data:', error);
    ElMessage.error('Failed to fetch data');
  }
  ElMessage.success("预览跳转成功");
  router.push({ path: '/preview' });
}
// pcAdmin workspace_id
const workspace_id = "e3dea0f5-37f2-4d79-ae58-490af3228069" as string;

// 用于操作input元素
let kmzFolderInput = ref(null)
let kmlFolderInput = ref(null)

// 定义响应式变量来存储文件列表和选择的文件夹路径
const files = ref([]);
const selectedFolderPath = ref('');
const baseURL = "C:/Users/wyk31/Desktop/waylines/pointRouter/"
// 暂存解析出来的航点
let pointlist = ref([])
// kmz解压kml
const fromKmzToKml = async () => {
  promptFolderSelection(kmzFolderInput);
  const path = await new Promise((resolve) => {
    kmzFolderInput.value?.addEventListener('change', (event) => {
      resolve(handleFolderSelect(event));
    });
  });
  console.log(`fromKmzToKml: ${path}`);
  // await getKmlFromKmz(filePath);
  try {
    await axios.post(`http://${ipConfig.ip}:6789/workspaces/${workspace_id}/waylines/kmzKml`,{"path": path},{
		headers: {
      'Content-Type': 'application/json',
			'x-auth-token': (localStorage.getItem('x-auth-token') || ''),
		},
	})
  } catch (error) {
    // 处理错误情况，例如打印错误信息或显示提示
    console.error('Error fetching data:', error);
    ElMessage.error('Failed to fetch data');
  }
  ElMessage.success("kmz解压kml成功");
}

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
    // 处理错误情况，例如打印错误信息或显示提示
    console.error('Error fetching data:', error);
    ElMessage.error('Failed to fetch data');
  }
}

// 触发文件夹选择的方法
const promptFolderSelection = (folderInput) => {
  if (folderInput.value) {
    folderInput.value.click(); // 触发<input>的点击事件，打开文件夹选择对话框
  } else {
    console.error('folderInput 未正确引用');
  }
};

// 处理文件夹选择事件的方法
const handleFolderSelect = event => {
  const selectedFiles = Array.from(event.target.files); // 获取选择的文件列表
  selectedFolderPath.value = getRootPath(selectedFiles); // 获取文件夹的根路径

  return selectedFolderPath.value;
};

// 获取文件夹根路径的方法
const getRootPath = (files) => {
  if (files.length === 0) {
    return ''; // 如果没有选择文件，返回空字符串
  }
  // 获取第一个文件的绝对路径
  const firstFile = files[0];

  const firstFileRelativePath = firstFile.webkitRelativePath;

  return baseURL + firstFileRelativePath;
};

onMounted(async() => {
  await getList();
  // handleQuery();
  if(!kmzFolderInput.value){
    console.error('kmzFolderInput 未正确引用');
  }
  if(!kmlFolderInput.value){
    console.error('kmlFolderInput 未正确引用');
  }
});
</script>
<template>
  <div class="drone-route-container">
    <el-row :gutter="20">
      <!-- 搜索表单 -->
      <el-col :lg="24" :xs="24">
        <div class="search-container">
          <el-form ref="queryFormRef" :model="queryParams" :inline="true">
            <el-form-item  prop="keywords">
              <el-input v-model="queryParams.keywords" placeholder="航线名称/描述" clearable style="width: 200px;left: 0px;margin: 0px;"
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
            <el-table-column key="name" label="航线名称" text-align="center" prop="name" width="140"/>
            <el-table-column label="航线数据" text-align="center" prop="line" />
            <el-table-column label="航线类型" text-align="center" prop="lineType" width="100"/>
            <el-table-column label="描述" text-align="center" prop="description" width="350"/>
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
                <el-button type="primary" link size="small" @click="handleDownload(scope.row.id)">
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

          <!-- 分页器 -->
          <el-pagination v-if="total > 0" :total="total" :hide-on-single-page="queryParams.pageNum === 1"
            layout="prev, pager, next,jumper" :background="background" :disabled="disabled"
            :page-size="10"
            :current-page="queryParams.pageNum"  @size-change="handleSizeChange"
            @current-change="handleCurrentChange()"/>
        </el-card>
      </el-col>
    </el-row>

    <!-- 航线表单弹窗 -->
    <el-drawer v-model="dialog.visible" :title="dialog.title" append-to-body @close="handleCloseDialog">
      <!-- 航线新增/编辑表单 -->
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
          <!-- <el-button type="primary">确 定</el-button> -->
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