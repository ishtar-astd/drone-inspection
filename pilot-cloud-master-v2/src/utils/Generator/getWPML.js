import axios from 'axios';

export const GetWPML = async() => {
  try {
    await axios.get('http://127.0.0.1:6789/generateWpml',{
		headers: {
			'x-auth-token': (localStorage.getItem('x-auth-token') || '')
		},
	}).then((res) => {
      return res.data;
    });
  } catch (error) {
    // 处理错误情况，例如打印错误信息或显示提示
    console.error('Error fetching data:', error);
  }
}
