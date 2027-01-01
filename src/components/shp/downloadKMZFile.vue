<template>
	<div>
		<!-- <el-button type="primary" style="margin-top: -6.5%;width: 45%;margin-bottom: 5px;" :disabled=shapefileStore.state @click="handleClick">解析shp生成航线</el-button> -->
		<el-button type="primary" style="width: 82%;position: relative;left: 10%;" :disabled=shapefileStore.state @click="handleClick">解析shp生成航线</el-button>
	</div>
</template>

<script setup>
import JSZip from 'jszip'
import { saveAs } from 'file-saver'
import axios from 'axios';
import { ElMessage,ElButton } from 'element-plus';
import useShapefileStore from '@/store/editOrOnduty/shapefile';
import { convertToArrayOfWaypoints } from '@/utils/routeModel/arrayToPoints'
import { ipConfig } from '@/types/ip_sn';
const shapefileStore = useShapefileStore()
console.log(shapefileStore.pointsFromShapefile)
const waypoints = {
 waypoints:convertToArrayOfWaypoints(shapefileStore.pointsFromShapefile)
}
  
  const GetKML = () => {
	return axios.post(`http://${ipConfig.ip}:6789/autoKml`,waypoints, {
	  headers: {
		'x-auth-token': (localStorage.getItem('x-auth-token') || '')
	  },
	}).then(res => res.data);
  }
  
  const GetWPML = () => {
	return axios.post(`http://${ipConfig.ip}:6789/autoWpml`,waypoints, {
	  headers: {
		'x-auth-token': (localStorage.getItem('x-auth-token') || '')
	  },
	}).then(res => res.data);
  }
  
  const zipFile = (kmlData, wpmlData) => {
	const zip = new JSZip();
	const wpmzFolder = zip.folder('wpmz');
	wpmzFolder.file('template.kml', kmlData);
	wpmzFolder.file('waylines.wpml', wpmlData);
	// wpmzFolder.folder('res');
	zip.generateAsync({ type: 'blob' }).then((content) => {
	  saveAs(content, 'pilotRoute.kmz');
	});
  }
  
  const handleClick = async () => {
	try {
	  // 使用 Promise.all 等待两个请求都完成
	  const [kmlData, wpmlData] = await Promise.all([GetKML(), GetWPML()]);
	  zipFile(kmlData, wpmlData);
	  ElMessage.success('正在下载航线文件(kmz)');
	} catch (error) {
	  console.error('Error fetching data:', error);
	  ElMessage.error('Failed to fetch data');
	}
  }
  </script>