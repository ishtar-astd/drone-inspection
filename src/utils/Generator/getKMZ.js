  import JSZip from 'jszip'
  import { saveAs } from 'file-saver'
  import axios from 'axios';
  import { ElMessage } from 'element-plus';
  import { convertToArrayOfWaypoints } from '@/utils/routeModel/arrayToPoints'
  import { postKml, postWpml } from '@/api/pilotRouter/downloadKmz'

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
    try {
      const [kmlData, wpmlData] = await Promise.all([GetKML(pointList), GetWPML(pointList)]);
      zipFile(kmlData, wpmlData);
      ElMessage.success('正在下载航线文件(kmz)');
    } catch (error) {
      console.error('Error fetching data:', error);
      ElMessage.error('Failed to fetch data');
    }
  }
  export default handleClick