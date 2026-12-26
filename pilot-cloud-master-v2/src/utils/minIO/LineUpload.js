import { ElMessage } from 'element-plus';
import { initMinio, putObject } from 'minio-js'

export default function handleFiles(event) {
	try {
		var f = event.target.files[0];
		let reader = new FileReader();
		reader.readAsArrayBuffer(f);
		reader.onload = function (e) {
			let res = e.target.result; //ArrayBuffer
			//初始化
			initMinio({
				// endPoint: '192.168.x.xxx',
				endPoint: '127.0.0.1',
				port: 9000,
				useSSL: false,
				accessKey: (import.meta.env.LOCAL_MINIO_ACCESS_KEY || ''),
				secretKey: (import.meta.env.LOCAL_MINIO_SECRET_KEY || ''),
        		bucketName: 'wpmz',
			});
			//上传,callback是回调函数
			putObject('wpmz', res, f.name, callback);
		};
	} catch (error) {
		ElMessage({
			showClose: true,
			message: '错误:' + error,
			type: 'error',
			duration: 0,
		});
	}
}

function callback(err, data) {
	if (err) {
		ElMessage({
			showClose: true,
			message: '上传失败,错误:' + err.message,
			type: 'error',
			duration: 0,
		});
	} else {
		ElMessage({
			showClose: true,
			message: '上传成功',
			type: 'success',
		});
	}
}