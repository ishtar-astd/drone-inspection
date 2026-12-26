import { ElMessage } from 'element-plus'

function uavLineCreate(lineWidth,coordsArrayofLeft,coordsArrayofRight){
    const lineLimit = 5// 影响单行双行道路宽度
    const sideLimit = 2// 影响无人机贴边飞行距离
    let routeArray = []
    const lngMeter = 360/31544206.349
    const latMeter = 360/40075016.686
    let leftRate,rightRate,leftTheta,rightTheta
    // 道路宽度小于5m，无人机沿着中心线飞行，飞行1次
    if(lineWidth <= lineLimit && lineWidth > 2){
        // 无人机沿着中心线飞行
        if(coordsArrayofLeft.length !== 0 && coordsArrayofRight.length !== 0 ){
            if(coordsArrayofLeft.length !== coordsArrayofRight.length){
                ElMessage.error("左右边线坐标数组长度不一致");
                return;
            }
            // 飞行1次
            for(let i = 0; i < coordsArrayofLeft.length; i++){
                routeArray.push((coordsArrayofLeft[i][0]+coordsArrayofRight[i][0])/2,(coordsArrayofLeft[i][1]+coordsArrayofRight[i][1])/2);
            }
            return routeArray;
        }
        else{
            ElMessage.error("请传入正确的坐标数组，检查是否为空，路线宽度合理");
        }
    }// 道路宽度大于5m，无人机沿左右边线至道路3m距离飞行，来回飞行2次
    else
    {
        if(coordsArrayofLeft.length !== 0 && coordsArrayofRight.length !== 0 ){
            if(coordsArrayofLeft.length !== coordsArrayofRight.length){
                ElMessage.error("左右边线坐标数组长度不一致");
                return;
            }

            // 算法实现
            // 1、正北方向
            if(coordsArrayofLeft[0][0] < coordsArrayofRight[0][0] && coordsArrayofLeft[0][1] === coordsArrayofRight[0][1]){
                for(let i = 0; i < coordsArrayofLeft.length; i++){
                    routeArray.push(coordsArrayofLeft[i][0]+lngMeter*sideLimit,coordsArrayofLeft[i][1]);
                }
                for(let j = 0; j < coordsArrayofRight.length; j++){
                    routeArray.push(coordsArrayofRight[j][0]-lngMeter*sideLimit,coordsArrayofRight[j][1]);
                }
                return routeArray;
            }
            // 2、正东方向
            else if(coordsArrayofLeft[0][0] === coordsArrayofRight[0][0] && coordsArrayofLeft[0][1] < coordsArrayofRight[0][1]){
                for(let i = 0; i < coordsArrayofLeft.length; i++){
                    routeArray.push(coordsArrayofLeft[i][0],coordsArrayofLeft[i][1]-latMeter*sideLimit);
                }
                for(let j = 0; j < coordsArrayofRight.length; j++){
                    routeArray.push(coordsArrayofRight[j][0],coordsArrayofRight[j][1]+latMeter*sideLimit);
                }
                return routeArray;
            }// 其他任意方向
            else{
                // 计算左右边线斜率,粗略拟合
                leftRate = calLineRate(coordsArrayofLeft[0][0],coordsArrayofLeft[0][1],coordsArrayofLeft[coordsArrayofLeft.length-1][0],coordsArrayofLeft[coordsArrayofLeft.length-1][1]);
                rightRate = calLineRate(coordsArrayofRight[0][0],coordsArrayofRight[0][1],coordsArrayofRight[coordsArrayofRight.length-1][0],coordsArrayofRight[coordsArrayofRight.length-1][1]);
                leftTheta = Math.atan(leftRate)
                rightTheta = Math.atan(rightRate)
                if(leftTheta > 0)
                {
                    for(let i = 0; i < coordsArrayofLeft.length; i++){
                        routeArray.push(coordsArrayofLeft[i][0]+lngMeter*sideLimit*Math.cos(leftTheta),coordsArrayofLeft[i][1]-latMeter*sideLimit*Math.sin(leftTheta));
                    }
                    for(let j = 0; j < coordsArrayofRight.length; j++){
                        routeArray.push(coordsArrayofRight[j][0]-lngMeter*sideLimit*Math.cos(rightTheta),coordsArrayofRight[j][1]+latMeter*sideLimit*Math.sin(rightTheta));
                    }

                    return routeArray;
                }else{
                    for(let i = 0; i < coordsArrayofLeft.length; i++){
                        routeArray.push(coordsArrayofLeft[i][0]+lngMeter*sideLimit*Math.cos(leftTheta),coordsArrayofLeft[i][1]+latMeter*sideLimit*Math.sin(leftTheta));
                    }
                    for(let j = 0; j < coordsArrayofRight.length; j++){
                        routeArray.push(coordsArrayofRight[j][0]-lngMeter*sideLimit*Math.cos(rightTheta),coordsArrayofRight[j][1]-latMeter*sideLimit*Math.sin(rightTheta));
                    }
                    return routeArray;
                }
            }
        }
        else{
            ElMessage.error("请传入正确的坐标数组，检查是否为空，路线宽度合理");
        }
    }
}

// 处理航线数组
const processRouteArray = (lineWidth,array) => {
    if (!array || array.length === 0) {
      console.error('航线数组为空或未定义');
      return [];
    }
  
    if (lineWidth > 5) {
      // 大于5m，分为两条航线
      const midIndex = Math.floor(array.length / 2);
      return [
        array.slice(0, midIndex).map((point, index) => {
          return [point, array[midIndex + index]];
        }),
        array.slice(midIndex).map((point, index) => {
          return [point, array[midIndex + index]];
        }),
      ];
    } else {
      // 小于等于5m，为一条航线
      return [array.map((point, index) => {
        return [point, array[index]];
      })];
    }
};

export {
    uavLineCreate,
    processRouteArray
}

// 计算函数斜率
function calLineRate(x1,y1,x2,y2){
const lngMeter = 360/31544206.349
const latMeter = 360/40075016.686
  let x = (x2 - x1)*lngMeter;
  let y = (y2 - y1)*latMeter;
    return y/x;
}