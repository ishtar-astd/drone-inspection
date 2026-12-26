  import JSZip from 'jszip'
  import { saveAs } from 'file-saver'
  import { ElMessage } from 'element-plus';
  import { convertToArrayOfWaypoints } from '@/utils/routeModel/arrayToPoints'
  import { postKml, postWpml } from '@/api/pilotRouter/downloadKmz'
  import { gcj02towgs84 } from '@/vendors/coordtransform'
  import useLineStore from '@/store/editOrOnduty/line';
  import { watch } from 'vue';
  const lineStore = useLineStore()

  watch(lineStore.pointList, (newValue) => {
    console.log('pointList changed:', newValue);
  }, { deep: true });

  const wgs84Coords = lineStore.pointList.map((coord) => gcj02towgs84(coord[0],coord[1]))
  console.log(wgs84Coords)

  // gcj02转wgs84
  const GCJ02ToWGS84System = (pointList) => {
      const wgs84Coords = pointList.map((coord) => gcj02towgs84(coord[0],coord[1]))
      return wgs84Coords
  }
  // 创建后端需要的航点数据格式
  const generateWaypoints = (pointList) => {
    const waypoints = {
        waypoints:convertToArrayOfWaypoints(pointList)
       }
       return waypoints
  }
  const GetKML = (pointList) => {
    const waypoints = generateWaypoints(pointList)
    return postKml(waypoints)
  }
  
  const GetWPML = (pointList) => {
    const waypoints = generateWaypoints(pointList)
    return postWpml(waypoints)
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
  
   const handleClick = async (pointList) => {
    console.log('处理方法中获取的pointList',pointList)
    const wgs84Coords = GCJ02ToWGS84System(pointList)
    console.log('转换为wgs84坐标系下的的pointList',wgs84Coords)

    const dockPoints = generateWaypoints(wgs84Coords)
    console.log('dockPoints',dockPoints)
    try {
      // 判断输入类型是否为dock支持的机型
      if (lineStore.droneType === 91) {
        // 创建waypoints的txt内容
        const waypointsTxt = JSON.stringify(dockPoints, null, 2);
        console.log("waypointsTxt",waypointsTxt)
        // 使用file-saver保存txt文件到指定目录
        const blob = new Blob([waypointsTxt], { type: 'text/plain' });
        saveAs(blob, 'dock wayline.txt');
      }
      else{
        // 使用 Promise.all 等待两个请求都完成
        const [kmlData, wpmlData] = await Promise.all([GetKML(wgs84Coords), GetWPML(wgs84Coords)]);
        zipFile(kmlData, wpmlData);
        ElMessage.success('正在下载航线文件(kmz)');
      }
      
    } catch (error) {
      console.error('Error fetching data:', error);
      ElMessage.error('Failed to fetch data');
    }
  }
  export default handleClick