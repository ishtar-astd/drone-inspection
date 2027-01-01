//封装一个函数获取结果上午下午或者晚上
export const getTime = () => {
    let message = '';
    //通过内置构造函数Data
    const hour = new Date().getHours();
    if (hour <= 9) {
        message = "早上"
    } else if (hour > 9 && hour <= 11) {
        message = "上午"
    } else if (hour > 11 && hour < 15) {
        message = "中午"
    } else if (hour >= 15 && hour <= 19) {
        message = "下午"
    } else {
        message = "晚上"
    }
    return message;
}