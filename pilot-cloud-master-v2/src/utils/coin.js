export function createRightArea(testArea){
    let area = testArea.slice(0,-1)
    let minCoord = area[1]
    let nextCoord = []
    let Result = []
    // 找到坐下角坐标
    for(let i=0;i<area.length;i++){
        if(area[i][1]<minCoord[1] && area[i][0]<minCoord[0]){
            let temp = minCoord
            minCoord = area[i]
            area[i] = temp
        }
    }
    Result.push(minCoord)
    // 判断是否右拐
    for(let i=0; i<area.length-2;i++){
       while(area.length-2-i){
        if(isRightTurn(area[i],area[i+1],area[i+2])){
            nextCoord.push(area[i+1])
        }
        else if(isRightTurn(area[i],area[i+2],area[i+1])){
            nextCoord.push(area[i+2])
        }
       }
       for(let j=0;j<nextCoord.length;j++){
        let maxAngle = 0
           if(angle){
               
           }
       }
    }
    return Result
}
// 判断右拐 
function isRightTurn(p0,p1,p2){
    let v1 = [p1[0]-p0[0],p1[1]-p0[1]]
    let v2 = [p2[0]-p1[0],p2[1]-p1[1]]
    let cross = v1[0]*v2[1]-v1[1]*v2[0]
    return cross>0
}
// 计算右拐角度
function angle(p0,p1,p2){
    let v1 = [p1[0]-p0[0],p1[1]-p0[1]]
    let v2 = [p2[0]-p1[0],p2[1]-p1[1]]
    let dot = v1[0]*v2[0]+v1[1]*v2[1]
    let det = v1[0]*v2[1]-v1[1]*v2[0]
    return Math.atan2(det,dot)
}

