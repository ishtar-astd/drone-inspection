import JSZip from 'jszip'// 文件压缩
import { saveAs } from 'file-saver'// 压缩后压缩包下载
import JSONToKML from './JSONToKML'// JSON转KML
import JSONToWPML from './JSONToWPML'// JSON转WPML
export default function zipFile(kmlFile,wpmlFile) {
    const zip = new JSZip();
    // 生成KML文件
    zip.file('template.kml', JSONToKML(kmlFile));
    // 生成WPML文件
    zip.file('waylines.wpml', JSONToWPML(wpmlFile));
    // 添加res文件夹存储辅助图片
    zip.folder('res');
    // 生成zip文件
    zip.generateAsync({ type: 'blob' }).then((content) => {
      saveAs(content, 'wpmz.zip');
    });
  }