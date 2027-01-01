<template>
	<div>
		<el-button type="primary" @click="handleClick">下载航线文件</el-button>
	</div>
</template>

<script setup>
import JSZip from 'jszip'
import { saveAs } from 'file-saver'
import axios from 'axios';
import { ElMessage,ElButton } from 'element-plus';
import useLineStore from '@/store/editOrOnduty/line';
import { convertToArrayOfWaypoints } from '@/utils/routeModel/arrayToPoints'
import { gcj02towgs84 } from '@/vendors/coordtransform'
import { ipConfig } from '@/types/ip_sn';
import { DOCK_TYPE } from '@/types/device';
const lineStore = useLineStore()
const wgs84Coords = lineStore.pointList.map((coord) => gcj02towgs84(coord[0],coord[1]))
console.log(wgs84Coords)
const waypoints = {
 waypoints:convertToArrayOfWaypoints(wgs84Coords)
}
  
  const GetKML = () => {
	return axios.post(`http://${ipConfig.ip}/autoKml`,waypoints, {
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

	  // 判断输入类型是否为dock
	  if (lineStore.type === DOCK_TYPE.Dock2) {
      // 创建waypoints的txt内容
      const waypointsTxt = JSON.stringify(waypoints, null, 2);
      // 使用file-saver保存txt文件到指定目录
      const blob = new Blob([waypointsTxt], { type: 'text/plain' });
      saveAs(blob, 'C:\\Users\\wyk31\\Desktop\\mockData\\waylines\\dock\\waypoints.txt');
      console.log('waypoints已保存至C:\\Users\\wyk31\\Desktop\\mockData\\waylines\\dock目录下');
		}
	} catch (error) {
	  console.error('Error fetching data:', error);
	  ElMessage.error('Failed to fetch data');
	}
  }
  </script>