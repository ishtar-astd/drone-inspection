<script setup>
import { ElMessage } from 'element-plus';
import { initMinio, putObject, listObjects } from 'minio-js';
import { ipConfig } from '@/types/ip_sn';

import { insertHistory } from '@/api/postgresql/historyAPI';

async function handleFiles(event) {
  try {
    const f = event.target.files[0];
    if (!f) return;

    const fileName = f.name;
    const fileType = fileName.slice(-3).toLowerCase();
    if (fileType !== 'kmz') {
      ElMessage.warning('仅支持上传 .kmz 文件');
      return;
    }

    initMinio({
      endPoint: ipConfig.ip,
      port: 9000,
      useSSL: false,
      accessKey: (import.meta.env.LOCAL_MINIO_ACCESS_KEY || ''),
      secretKey: (import.meta.env.LOCAL_MINIO_SECRET_KEY || ''),
      bucketName: 'cloud',
    });

    const prefix = 'historyWayline/';
    let kmzCount = 0;

    try {
      const stream = listObjects('cloud', prefix, true);
      const objects = [];

      stream.on('data', (obj) => {
        if (obj.name && obj.name.endsWith('.kmz')) {
          objects.push(obj);
        }
      });

      await new Promise((resolve, reject) => {
        stream.on('end', () => resolve());
        stream.on('error', (err) => reject(err));
      });

      kmzCount = objects.length;
	  console.log(objects);
	  console.log(kmzCount);
    } catch (listErr) {
		
      kmzCount = 8; // 出错时直接设为0（避免id=1）
    }

    const id = kmzCount + 1; // 直接计算id

    const reader = new FileReader();
    reader.readAsArrayBuffer(f);
    reader.onload = async function (e) {
      const res = e.target.result;
      const objectKey = `${prefix}${fileName}`;

      putObject('cloud', res, objectKey, (err, data) => {
        if (err) {
          ElMessage.error('MinIO 上传失败: ' + err.message);
          return;
        }

        // ✅ 关键修改：直接插入数据库（无任何检查）
        const historyData = {
          id: id,
          line: fileName,
          lineType: 'kmz',
          name: '模拟航线',
          description: null,
          path: 'c:/Users/wyk31/Desktop/waylines/pointRouter/01/01.kmz1.kml',
          // ✅ 强制设置当前日期（避免数据库报错）
          createTime: new Date().toISOString().split('T')[0]
        };

        insertHistory(historyData).then(response => {
          if (response > 0) {
            ElMessage.success(`航线已保存 (ID: ${id})`);
          } else {
            ElMessage.warning(`数据库保存失败 (ID: ${id})`);
          }
        }).catch(apiError => {
          ElMessage.error('API 调用失败: ' + apiError.message);
        });
      });
    };
  } catch (error) {
    ElMessage.error('处理失败: ' + error.message);
  }
}
</script>

<template>
  <div>
    <form id="form">
      <label for="submit">
        <div class="lBut"><span>上传至MinIO</span></div>
      </label>
      <input id="submit" type="file" style="display: none" @change="handleFiles" />
    </form>
  </div>
</template>

<style scoped>
.lBut {
  width: 115px;
  height: 32px;
  font-size: 15px;
  line-height: 1.15;
  display: flex;
  justify-content: center;
  align-items: center;
  margin-left: 5px;
  border-radius: 4px;
  padding: 8px 10px;
  transition: all 0.5s;
  white-space: nowrap;
  background-color: #409eff;
  color: white;
  border: 1px solid #409eff;
  cursor: pointer;
}
.lBut:hover {
  background-color: #66b1ff;
  border-color: #66b1ff;
}
</style>