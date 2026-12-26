// time
export function convertSecondsToTime(seconds) {
    let hours = Math.floor(seconds / 3600)// 计算小时数
    let minutes = Math.floor((seconds % 3600) / 60) // 计算分钟数
    let secs = seconds % 60 // 计算剩余的秒数

    return [hours, minutes, secs]
}