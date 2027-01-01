import { ref } from 'vue';
import { ElMessage } from 'element-plus';
export default function handleFileChange(event) {
  const jsonData = ref(null);
    const file = event.target.files[0];
    if (file && file.type.match('application/json')) {
      const reader = new FileReader();
      reader.onload = (e) => {
        try {
          jsonData.value = JSON.parse(e.target.result);
          ElMessage.success('JSON 文件解析成功!');
        } catch (error) {
          console.error('解析 JSON 时出错:', error);
          ElMessage.error('解析 JSON 时出错!');
        }
      };
      reader.readAsText(file);
    }
  }