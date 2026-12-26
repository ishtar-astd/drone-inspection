import useLineStore from '@/store/editOrOnduty/line'
const lineStore = useLineStore()

export const getIdForDelete = async (lon,lat) => {
    const pointList = await lineStore.getPointListForDelete()
    console.log('hanshuneibu 获取的数组集合:', pointList)
    pointList.forEach((item) => {
        if(item[0][0].toFixed(3) === lon && item[0][1].toFixed(3) === lat){
            console.log('删除的id:', item[1])
            lineStore.deleteId = item[1]
            return item[1]
        }
    })
    return null
}