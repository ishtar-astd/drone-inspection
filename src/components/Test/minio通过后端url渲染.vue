<script setup>
import { ElMessage } from 'element-plus';
import { initMinio, putObject } from 'minio-js'

function handleFiles(event) {
	try {
		var f = event.target.files[0];
		let reader = new FileReader();
		reader.readAsArrayBuffer(f);
		reader.onload = function (e) {
			let res = e.target.result; //ArrayBuffer
			//初始化
			initMinio({
				endPoint: '127.0.0.1',
				port: 9000,
				useSSL: false,
				accessKey: (import.meta.env.LOCAL_MINIO_ACCESS_KEY || ''),
				secretKey: (import.meta.env.LOCAL_MINIO_SECRET_KEY || ''),
        		bucketName: 'cloud',
			});
			//上传,callback是回调函数
			putObject('cloud', res, f.name, callback);
		};
	} catch (error) {
		ElMessage.error('上传失败'+error);
		console.log(error);
	}
}

function callback(err, data) {
	if (err) {
		ElMessage.error('上传失败'+err);
		console.log(err);
	} else {
		ElMessage.success('上传成功');
	}
}
</script>
<template>
<div>
	<form id="form">
		<label for="submit">
			<div class="lBut"><span>上传至minio</span></div>
		</label>
		<input id="submit" type="file" style="display: none" @change="handleFiles" />
	</form>
  <el-button type="primary" @click="download">下载</el-button>
</div>
</template>
<style scoped>
.lBut{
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
}
</style>