  import JSZip from 'jszip'
  import { saveAs } from 'file-saver'
  import axios from 'axios';
  import { ElMessage } from 'element-plus';
  import { convertToArrayOfWaypoints } from '@/utils/routeModel/arrayToPoints'
  import { postKml, postWpml } from '@/api/pilotRouter/downloadKmz'
  import { useFlightStore } from '@/views/planeRoute/Management/buildingroute/flightStore.ts';
  
  
  const flightStore = useFlightStore();

  // 创建后端需要的航点数据格式
  const generateWaypoints = () => {
    const waypoints = flightStore.createwaylinetemplate()
       return waypoints
  }

  const GetKML = () => {
    const waypoints = generateWaypoints()
    return postKml(waypoints)
  }
  
  const GetWPML = () => {
    const waypoints = generateWaypoints()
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
  
   const handleClick = async () => {
    try {
      const [kmlData, wpmlData] = await Promise.all([GetKML(), GetWPML()]);
      zipFile(kmlData, wpmlData);
      ElMessage.success('正在下载航线文件(kmz)');
    } catch (error) {
      console.error('Error fetching data:', error);
      ElMessage.error('Failed to fetch data');
    }
  }
  export default handleClick