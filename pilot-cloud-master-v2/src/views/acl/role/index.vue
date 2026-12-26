<template>
        <div class="role-manage-container">
          <!-- 角色管理表格 -->
          <el-table
            v-loading="loading"
            :data="roleData"
            style="width: 100%"
          >
            <el-table-column label="角色名" prop="name" width="100"></el-table-column>
            <el-table-column label="角色类型" prop="type" width="100">
              <template #default="{ row }">
                <span>{{ row.type === 'web' ? 'Web端' : 'Pilot端' }}</span>
              </template>
            </el-table-column>
            <el-table-column label="工作区间" prop="workspace"></el-table-column>
            <el-table-column label="创建时间" prop="createTime" width="160"></el-table-column>
            <el-table-column label="邮箱" prop="email" width="200"></el-table-column>
            <el-table-column label="通讯账号" prop="account"></el-table-column>
            <el-table-column label="密码" prop="password"></el-table-column>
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
      import { ElTable, ElTableColumn, ElButton, ElMessage } from 'element-plus';
      
      // 模拟数据
      const mockRoles = reactive([
        {
          id: 1,
          name: '管理员1',
          type: 'web',
          workspace: '技术研发部',
          createTime: '2024-08-01',
          email: 'admin@example.com',
          account: 'adminAccount',
          password: ''
        },
        {
          id: 2,
          name: '管理员2',
          type: 'pilot',
          workspace: '飞行操作部',
          createTime: '2024-09-15',
          email: 'pilot@example.com',
          account: 'pilotAccount',
          password: ''
        },
      ]);
      
      // 响应式数据
      const roleData = ref([]);
      const loading = ref(false);
      
      onMounted(() => {
        fetchRoleData();
      });
      
      const fetchRoleData = async () => {
        loading.value = true;
        setTimeout(() => {
          roleData.value = mockRoles;
          loading.value = false;
        }, 200);
      };
      
      const handleEdit = (row) => {
        console.log('编辑角色', row);
        // 这里可以添加编辑角色的逻辑
      };
      
      const handleDelete = (id) => {
        const index = roleData.value.findIndex(role => role.id === id);
        if (index !== -1) {
          roleData.value.splice(index, 1);
        }
        ElMessage({
          message: '删除成功',
          type: 'success'
        });
      };
      </script>
      
      <style scoped>
      .role-manage-container {
        padding: 0px;
        min-height: 100%;
        opacity: 0.95;
      }
      </style>