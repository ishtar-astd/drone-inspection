<script setup>
import { onMounted, onUnmounted, ref, watch } from "vue";
import * as Cesium from "cesium";
// import { ElMessage } from "element-plus";
import latlng from '@/components/cesiumComponents/BigLatLon.vue'
import particalIamge from "@/assets/icons/dji_logo.png";
import linePanel from "./linePanel.vue";// 左侧控制组件
import dronePanel from "./dronePanel.vue";// 右侧控制组件
import actionPanel from "./pointSettingPanel/actionPanel.vue";
import useKmlPointListStore from '@/store/pointFromKml/kmlPointList'
import useActionPanelStore from '@/store/pointFromKml/panel/actionPanel'

const kmlPointListStore = useKmlPointListStore()
const actionPanelStore = useActionPanelStore()
let coordinateString = ref('');
var createPoint // 创建航线方法
var createLine // 创建航线方法
var particleSystem // 粒子效果
// 暂存用于加载至czm中的航点数据
const points = ref([]);

if(kmlPointListStore.pointFromKmlList.length){
    for (let i = 1 ; i <= kmlPointListStore.pointFromKmlList.length; i++) {
    points.value.push({
        id: i,
        coord:[...kmlPointListStore.pointFromKmlList[i-1],100]
      });
    }
}
else{
    coordinateString.value = localStorage.getItem('pointFromKmlList')
        // 将字符串分割成一维数组
    const coordinatesArray = coordinateString.value.split(',');

    // 将一维数组转换为二维数组，每两个元素组成一个子数组
    const changePoints = [];
    for (let i = 0; i < coordinatesArray.length; i += 2) {
    if (i + 1 < coordinatesArray.length) {
        changePoints.push([parseFloat(coordinatesArray[i]), parseFloat(coordinatesArray[i + 1])]);
    }
    }
    for (let i = 1 ; i <= changePoints.length; i++) {
    points.value.push({
        id: i,
        coord:[...changePoints[i-1],100]
    });
    }
}
const isInit = ref(false); // 弹窗是否初始化
const addDiv = ref(null); // 弹窗容器
const addtitle = ref(null); // 弹窗标题
const addcontent = ref(null); // 弹窗内容
const commonAltitude = 70

const isVisible = ref(false); // 弹窗是否可见
const clickPoint = ref(null); // 点击点的笛卡尔坐标
const cartesian2 = ref(null); // 屏幕坐标
const removeHandler = ref(null); // 帧率监听事件的移除函数
const cartographic = ref(null); // 笛卡尔坐标转地理坐标
var lon = ref(null)
var lat = ref(null)
var height = ref(null)
var selectedId = ref(null)
// 初始化弹窗
const initTool = (frameDiv) => {
  if (isInit.value) return;

  // 创建弹窗容器
  const rightdiv = document.createElement("DIV");
  rightdiv.className = "tooltipdiv-right";
  rightdiv.style = `
    position: absolute;
    width: 200px;
    min-height: 100px;
    max-height: 300px;
    background: rgba(49, 68, 83, 0.7);
    border-radius: 4px;
    box-shadow: 2px 4px 5px #888888;
    z-index: 6;
  `;

  // 创建弹窗箭头
  const arrow = document.createElement("DIV");
//   arrow.className = "tooltip-arrow";
  arrow.style = `
    position: absolute;
    left: -24px;
    top: 38px;
    width: 0;
    height: 0;
    border-top: 12px solid transparent;
    border-right: 12px solid rgba(49, 68, 83, 0.7);
    border-bottom: 12px solid transparent;
    border-left: 12px solid transparent;
  `;
  rightdiv.appendChild(arrow);

  // 创建弹窗标题
  const title = document.createElement("DIV");
  title.className = "tooltipdiv-inner";
  title.style = `
    width: 100%;
    height: 25px;
    line-height: 25px;
    text-align: center;
    background: rgba(49, 68, 83, 0.9);
    color: white;
    border-radius: 4px 4px 0 0;
  `;

//   // 标题处的关闭弹窗按钮
//   const closePanelButton = document.createElement("button")
//   closePanelButton.style =  `width:20px`
//   closePanelButton.click = ()=>{
//       isVisible.value = false
//   }
//   rightdiv.appendChild(closePanelButton)

  rightdiv.appendChild(title);

  // 创建弹窗内容
  const content = document.createElement("DIV");
  content.className = "tooltipdiv-content";
  content.style = `
    width: 200px;
    box-sizing: border-box;
    padding: 10px;
    overflow-y: auto;
    word-break: break-all;
    font-size: 14px;
    color: #fff;
  `;
  rightdiv.appendChild(content);
  // 创建打开航点处理按钮
  const openPointButton = document.createElement("button");
  openPointButton.innerHTML = "航点动作编辑";
  openPointButton.style = `
    position: relative;
    display: inline-flex;
    left: 25%;
    margin-bottom: 5px;
    align-items: center;
    justify-content: center;
    white-space: nowrap;
    box-sizing: border-box;
    padding: 7px 10px;
    background-color: #fff;
    border: 1px solid #dcdfe6;
    color: #606266;
    font-size: 13px;
    font-weight: bold;
    cursor: pointer;
    transition: all 0.3s;
    border-radius: 4px;
    `
   const handleClick = (index) => {
        actionPanelStore.isSetting = true
        actionPanelStore.index = index
    }
    
    openPointButton.onclick = () => handleClick(selectedId.value-1)

    rightdiv.appendChild(openPointButton);
    // 将弹窗添加到 Cesium 容器中
    addDiv.value = rightdiv;
    addtitle.value = title;
    addcontent.value = content;
    frameDiv.appendChild(rightdiv);

    // 标记弹窗已初始化
    isInit.value = true;
};

// 控制弹窗显隐
const setVisible = (visible) => {
  if (!isInit.value) return;
  addDiv.value.style.display = visible ? "block" : "none";
};

// 控制弹窗定位和内容
const showAt = (position, message, content) => {
  if (!isInit.value) return;
  if (position && message && content) {
    setVisible(true);
    addtitle.value.innerHTML = message;
    addcontent.value.innerHTML = content;
    addDiv.value.style.left = position.x + 30 + "px";
    addDiv.value.style.top = position.y - 50 + "px";
  }
};

// viewer挂载到全局
const viewer = ref(null);
// 设置cesium的token
Cesium.Ion.defaultAccessToken =   (import.meta.env.VITE_CESIUM_TOKEN_2 || '');
  onMounted(() => {
  viewer.value = new Cesium.Viewer("cesiumContainer", {
    // imageryProvider: new Cesium.ArcGisMapServerImageryProvider({
    //   url:
    //     'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer'
    // }),
    terrainProvider: new Cesium.createWorldTerrain({
      requestWaterMask: true,
      requestVertexNormals: true,
      willReadFrequently: true,
    }),
    geocoder: true,
    homeButton: false,
    sceneModePicker: true,
    baseLayerPicker: true,
    navigationHelpButton: false,
    shouldAnimate: true,// 是否动画
    imageryProviderViewModels: Cesium.createDefaultImageryProviderViewModels(),// 图层选择
    terrainProviderViewModels: Cesium.createDefaultTerrainProviderViewModels(),// 地形选择
    animation: false,
    timeline: false,
    fullscreenButton: false,
    vrButton: false,
    // 关闭点选出现的提示框
    selectionIndicator: false,
    infoBox: false,
  });
  viewer.value._cesiumWidget._creditContainer.style.display = "none";
  viewer.value.scene.globe.depthTestAgainstTerrain = true;//解决地形遮挡entity问题
  viewer.value.camera.flyTo({
    // destination: Cesium.Cartesian3.fromDegrees(kmlPointListStore.pointFromKmlList[0],kmlPointListStore.pointFromKmlList[1], 3000), //目标点坐标
    destination: Cesium.Cartesian3.fromDegrees(115.821287,28.718228, 3000), //目标点坐标
    orientation: {
      heading: Cesium.Math.toRadians(0.0),// 左右方向
      pitch: Cesium.Math.toRadians(-90.0),// 上下方向
      roll: Cesium.Math.toRadians(0.0),// // 镜头（屏幕）到定位目标点（实体）的距离
    },
    duration: 0 // 飞行时间
  })
  window.viewer = viewer.value;

  createPoint = (i, lon, lat, height) => {
        const position = Cesium.Cartesian3.fromDegrees(lon, lat, height);
        viewer.value.entities.add({
            id: `point-${i}`,
            position: position,
            point: {
                pixelSize: 10,
                color: Cesium.Color.DEEPSKYBLUE ,
                outlineColor: Cesium.Color.WHITE,
                outlineWidth: 2
            },
            label: {
                text: `航点${i + 1}: lon:${lon.toFixed(6)} lat:${lat.toFixed(6)}`,
                scale: 0.6,
                fillColor: Cesium.Color.SEASHELL,
                verticalOrigin: Cesium.VerticalOrigin.BOTTOM,
                horizontalOrigin: Cesium.HorizontalOrigin.CENTER,
                pixelOffset: new Cesium.Cartesian2(25, 25)
            }
        });

    // 创建基于cesium贴地地形图的垂线
    viewer.value.entities.add({
        polyline: {
            positions: new Cesium.Cartesian3.fromDegreesArrayHeights([
                lon, lat, height,
                lon, lat, 0,
            ]),
            width: 5,
            material: Cesium.Color.AQUA,
        }
    });

    // 创建垂线标签
    viewer.value.entities.add({
        position: Cesium.Cartesian3.fromDegrees(lon, lat, height / 2),
        label: {
            text: `高程：${height}m`,
            font: '14px sans-serif',
            fillColor: Cesium.Color.SEASHELL,
            style: Cesium.LabelStyle.FILL_AND_OUTLINE,
            outlineWidth: 2,
            verticalOrigin: Cesium.VerticalOrigin.BOTTOM,// 垂直方向以底部为基准
            pixelOffset: new Cesium.Cartesian2(50, -10),// 偏移量,向下偏移10像素
        }
    })
    };

// 线
createLine = (beforeLon, beforeLat, beforeHeight, afterLon, afterLat, afterHeight, viewer) => {
    viewer.entities.add({
        polyline: {
            positions: new Cesium.Cartesian3.fromDegreesArrayHeights([
                beforeLon, beforeLat, beforeHeight,
                afterLon, afterLat, afterHeight,
            ]),
            width: 3,
            // material: Cesium.Color.LAWNGREEN,
            material: new Cesium.PolylineDashMaterialProperty({
                color: Cesium.Color.SKYBLUE,
                dashLength: 20.0,// 短划线长度
            })
        }
    })
}
// 对点集进行批处理
for (let i = 0; i < points.value.length; i++) {
    // 生成点
    createPoint(i,points.value[i].coord[0], points.value[i].coord[1], points.value[i].coord[2], viewer.value)
}
for (let i = 0; i < points.value.length - 1; i++) {
    // 按照顺序生成线
    createLine(points.value[i].coord[0], points.value[i].coord[1], points.value[i].coord[2], points.value[i + 1].coord[0], points.value[i + 1].coord[1], points.value[i + 1].coord[2], viewer.value)
}

  // 初始化弹窗
  initTool(viewer.value.cesiumWidget.container);

  // 添加点击事件监听
  const handler = new Cesium.ScreenSpaceEventHandler(viewer.value.scene.canvas);
  handler.setInputAction((click) => {
    const pick = viewer.value.scene.pick(click.position);
    console.log(pick);

    // 如果选中了实体
    if (pick && pick.id) {
      selectedId.value = Number(pick.id.id.split('-')[1])+1
      // 屏幕坐标转世界坐标
      const ellipsoid = viewer.value.scene.globe.ellipsoid;
      const cartesian = viewer.value.camera.pickEllipsoid(click.position, ellipsoid);
      cartesian2.value = cartesian;
      if (cartesian) {
        // 将笛卡尔坐标转换为地理坐标
        cartographic.value = Cesium.Cartographic.fromCartesian(cartesian);
        lon.value = Cesium.Math.toDegrees(cartographic.value.longitude);
        lat.value = Cesium.Math.toDegrees(cartographic.value.latitude);
        height.value = cartographic.value.height;
        if(cartographic.value.height === 0){
            height.value = commonAltitude
        }
        kmlPointListStore.selectedId = Number(pick.id.id.split('-')[1])
        // 显示弹窗
        showAt(click.position, "航点"+` ${Number(pick.id.id.split('-')[1])+1}`, `经度: ${lon.value.toFixed(6)}<br>纬度: ${lat.value.toFixed(6)}<br>高程: ${height.value.toFixed(2)}`);
      } else {
        setVisible(false);
      }
    } else {
      // 如果没有选中任何实体，隐藏弹窗
      setVisible(false);
    }
  }, Cesium.ScreenSpaceEventType.LEFT_CLICK);

  //相机移动开始事件
  viewer.value.scene.camera.moveStart.addEventListener(() => {
      removeHandler.value = viewer.value.scene.postRender.addEventListener(() => {
      console.log("start")
      if (cartographic.value) {
          isVisible.value = new Cesium.EllipsoidalOccluder(Cesium.Ellipsoid.WGS84, viewer.value.camera.position).isPointVisible(clickPoint);
          if (isVisible.value === false) {
          setVisible(false)
          } else {
          const changedCoordinates = Cesium.SceneTransforms.wgs84ToWindowCoordinates(viewer.value.scene, cartesian2.value);
          showAt(changedCoordinates, "航点"+`${selectedId.value}`, `经度: ${lon.value.toFixed(6)}<br>纬度: ${lat.value.toFixed(6)}<br>高程: ${height.value.toFixed(2)}`)
          cartographic.value = changedCoordinates
          }
      }
      })
  })
  //相机移动结束事件
  viewer.value.scene.camera.moveEnd.addEventListener(() => {
      console.log("end")
      removeHandler.value.call();
  })
})

watch(kmlPointListStore.pointFromKmlList, (newValue) => {
if (newValue) {
  // 更新 points 数组
  points.value = [];
  const newPoint = kmlPointListStore.pointFromKmlList
  for (let i = 1; i <= newPoint.length; i++) {
    points.value.push({
      id: i,
      coord: [...newPoint[i - 1], 100]
    });
  }
  // console.log(kmlPointListStore.altitude)
  // if (actionPanelStore.index !== undefined && actionPanelStore.index < points.value.length && kmlPointListStore.altitude !== 0) {
  //     points.value[actionPanelStore.index].coord[2] = kmlPointListStore.altitude;
  //   }
  // 清除 Cesium 中的实体
  viewer.value.entities.removeAll();
  viewer.value.scene.primitives.remove(particleSystem);
  // 重新生成点和线
  for (let i = 0; i < points.value.length; i++) {
    createPoint(i,points.value[i].coord[0], points.value[i].coord[1], points.value[i].coord[2], viewer.value);
  }
  for (let i = 0; i < points.value.length - 1; i++) {
    createLine(points.value[i].coord[0], points.value[i].coord[1], points.value[i].coord[2], points.value[i + 1].coord[0], points.value[i + 1].coord[1], points.value[i + 1].coord[2], viewer.value);
  }
} else {
  // 如果 newValue 为 null 或空字符串，执行清理操作
  viewer.value.entities.removeAll();
  viewer.value.scene.primitives.remove(particleSystem);
}
});
// // 行高动态调整
// watch(kmlPointListStore.relativeHeight, (newValue) => {
//   console.log(newValue)
// if (newValue) {
//   // 更新 points 数组
//   points.value = [];
//   const newPoint = kmlPointListStore.pointFromKmlList
//   for (let i = 1; i <= newPoint.length; i++) {
//     points.value.push({
//       id: i,
//       coord: [...newPoint[i - 1], 100]
//     });
//   }
//   if (actionPanelStore.index !== undefined && actionPanelStore.index < points.value.length) {
//       points.value[actionPanelStore.index].coord[2] = kmlPointListStore.altitude;
//     }
//   // 清除 Cesium 中的实体
//   viewer.value.entities.removeAll();
//   viewer.value.scene.primitives.remove(particleSystem);
//   // 重新生成点和线
//   for (let i = 0; i < points.value.length; i++) {
//     createPoint(i,points.value[i].coord[0], points.value[i].coord[1], points.value[i].coord[2], viewer.value);
//   }
//   for (let i = 0; i < points.value.length - 1; i++) {
//     createLine(points.value[i].coord[0], points.value[i].coord[1], points.value[i].coord[2], points.value[i + 1].coord[0], points.value[i + 1].coord[1], points.value[i + 1].coord[2], viewer.value);
//   }
// } else {
//   // 如果 newValue 为 null 或空字符串，可能需要执行一些清理操作
//   viewer.value.entities.removeAll();
//   viewer.value.scene.primitives.remove(particleSystem);
// }
// });
// // 航点编辑器
// const editorPoints = (operatorType ,lon, lat, height) => {
//     if (lon == '' || lat == '' || height == '') {
//         ElMessage({
//             message: "请输入完整的经纬度和航高",
//             type: "error",
//         });
//         return;
//     }
//     switch (operatorType) {
//         case 'add':
//             addToPointsArray(lon, lat, height);
//             break;
//         case 'edit':
//             EditPointsArray(lon, lat, height);
//             break;
//         case 'delete':
//             DeletePointsArray(lon, lat, height);
//             break;
//         default:
//           ElMessage.warning("无效操作")
//             break;
//     }
//     ElMessage({
//         message: "编辑成功",
//         type: "success",
//     });
// }
// // 添加航点
// const addToPointsArray = (lat,lon,height) => {

// }

// // 修改航点
// const EditPointsArray = (lat,lon,height) => {

// }

// // 删除航点
// const DeletePointsArray = (lat,lon,height) => {

// }

</script>
<template>
    <!-- 无人机位置信息组件 -->
    <latlng></latlng>
    <!-- 航线操作面板组件 -->
    <!-- <linePanel></linePanel> -->
    <!-- 无人机属性面板组件 -->
    <dronePanel></dronePanel>
    <div class="settingPanel" v-if="actionPanelStore.isSetting">
        <actionPanel></actionPanel>
    </div>
    <div id="cesiumContainer" ref="cesiumContainer"></div> 
</template>
<style scoped>
 #cesiumContainer{
    position: absolute;
    width: 100%;
    height: 100%;
    /* overflow: hidden; */
 }
 .settingPanel{
    position: absolute;
    top:25%;
    left: 40%;
    width: 330px;
    min-height: 200px;
    padding: 10px;
    border-radius: 10px;
    background-color: #fff;
    z-index: 7;
    opacity: 0.95;
 }
</style>
 
