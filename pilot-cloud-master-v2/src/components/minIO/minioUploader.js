// MinioUploader.js
import { ElMessage } from 'element-plus';
import { initMinio, putObject } from 'minio-js';
import { ipConfig } from '../../types/ip_sn'

export function uploadFileToMinio(file) {
  return new Promise((resolve, reject) => {
    try {
      let reader = new FileReader();
      reader.readAsArrayBuffer(file);
      reader.onload = function (e) {
        let res = e.target.result; // ArrayBuffer
        // 初始化
        initMinio({
          endPoint: ipConfig.ip,
          port: 9000,
          useSSL: false,
          accessKey: (import.meta.env.LOCAL_MINIO_ACCESS_KEY || ''),
          secretKey: (import.meta.env.LOCAL_MINIO_SECRET_KEY || ''),
          bucketName: 'cloud',
        });
        // 上传
        putObject('wpmz', res, file.name, (err, data) => {
          if (err) {
            ElMessage({
              showClose: true,
              message: '上传失败,错误:' + err.message,
              type: 'error',
              duration: 0,
            });
            reject(err);
          } else {
            ElMessage({
              showClose: true,
              message: '上传成功',
              type: 'success',
            });
            resolve(data);
          }
        });
      };
    } catch (error) {
      ElMessage({
        showClose: true,
        message: '错误:' + error,
        type: 'error',
        duration: 0,
      });
      reject(error);
    }
  });
}