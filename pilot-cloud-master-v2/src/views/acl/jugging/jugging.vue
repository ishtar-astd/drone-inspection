<template>
    <div class="user-manage-container">
      <!-- 用户管理表格 -->
      <el-table
        v-loading="loading"
        :data="userData"
        style="width: 100%"
      >
        <el-table-column label="用户名" prop="username" width="100"></el-table-column>
        <el-table-column label="用户类型" prop="userType" width="100">
          <template #default="{ row }">
            <span>{{ row.userType === 'web' ? 'Web端' : 'Pilot端' }}</span>
          </template>
        </el-table-column>
        <el-table-column label="VIP" prop="isVip" width="80">
          <template #default="{ row }">
            <el-tag>{{ row.isVip ? '是' : '否' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" prop="createTime" width="180"></el-table-column>
        <el-table-column label="邮箱" prop="email" width="200"></el-table-column>
        <el-table-column label="上线时间" prop="lastLoginTime"></el-table-column>
        <el-table-column label="通讯账号" prop="account"></el-table-column>
        <!-- 操作列 -->
        <el-table-column label="操作" fixed="right" width="200">
          <template #default="scope">
            <el-button type="primary" size="small" @click="handleEdit(scope.row)">
              编辑
            </el-button>
            <el-button type="danger" size="small" @click="handleDelete(scope.row.id)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </template>
  
  <script setup lang="ts">
  import { ref, reactive, onMounted } from 'vue';
  import { ElTable, ElTableColumn, ElButton, ElTag, ElMessage } from 'element-plus';
  
  // 模拟数据
  const mockUsers = reactive([
    {
      id: 1,
      username: 'john_doe',
      userType: 'web',
      isVip: true,
      createTime: '2023-08-01',
      email: 'john.doe@example.com',
      lastLoginTime: '2024-03-01 14:23:00',
      account: 'johndoe123',
    },
    {
      id: 2,
      username: 'jane_smith',
      userType: 'pilot',
      isVip: false,
      createTime: '2023-09-15',
      email: 'jane.smith@example.com',
      lastLoginTime: '2024-03-02 09:15:00',
      account: 'janesmith456',
    },
  ]);
  
  // 响应式数据
  const userData = ref([]);
  const loading = ref(false);
  
  onMounted(() => {
    fetchUserData();
  });
  
  const fetchUserData = async () => {
    loading.value = true;
    setTimeout(() => {
      userData.value = mockUsers;
      loading.value = false;
    }, 300);
  };
  
  const handleEdit = (row) => {
    console.log('编辑用户', row);
    // 这里可以添加编辑用户的逻辑
  };
  
  const handleDelete = (id) => {
    const index = userData.value.findIndex(user => user.id === id);
    if (index !== -1) {
      userData.value.splice(index, 1);
    }
    ElMessage.success('删除成功');
    
  };
  </script>
  
  <style scoped>
  .user-manage-container {
    padding: 0px;
    opacity: 0.95;
  }
  </style>