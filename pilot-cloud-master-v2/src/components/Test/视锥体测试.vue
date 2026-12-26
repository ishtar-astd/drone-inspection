<template>
    <div id="cesiumContainer" ref="cesiumContainer"></div>
  </template>
  <script setup>
  import { onMounted, ref } from "vue";
  import * as Cesium from "cesium";
  import { ElMessage } from "element-plus";
  // 存储临时json数据
  const jsonData = ref(null);
  
  // 设置cesium的token
  Cesium.Ion.defaultAccessToken =
    (import.meta.env.VITE_CESIUM_TOKEN || '');
  onMounted(() => {
    var viewer = new Cesium.Viewer("cesiumContainer", {
      terrainProvider: new Cesium.createWorldTerrain({
        requestWaterMask: true,
        requestVertexNormals: true,
        willReadFrequently: true,
      }),
    });
    // 实例化一个扫描类，传入viewer对象，无人机的飞行路径，无人机的模型
    let uav = new ScanRoom(viewer,{
    positions: [
      Cesium.Cartesian3.fromDegrees(116.3975, 39.9085, 100),
      Cesium.Cartesian3.fromDegrees(116.3975, 39.9085, 200),
      Cesium.Cartesian3.fromDegrees(116.3975, 39.9085, 300),
      Cesium.Cartesian3.fromDegrees(116.3975, 39.9085, 400),
      Cesium.Cartesian3.fromDegrees(116.3975, 39.9085, 500),
    ],
    allTimes: 120,
    model:{
      uri:'/public/static/CesiumDrone.glb',
      scale:100,// 模型缩放,放大100倍
    }
  })
  // 开始飞行
  uav.start();
  let cp;
  uav.on("flying",function(position,hpr,step){
    if(!cp){
      cp = new ConePrimitive(viewer,{
        position:position.clone(),
        distance:350,
        fov:60,
        aspect:1/2,
        rectOnGround:true,// 是否贴地
        outlineColor:Cesium.Color.RED,
        rectMaterial:Cesium.Color.RED.withAlpha(0.3),
        coneVisible:true,
        rectMaterial:videoElement
      });
      viewer.scene.primitives.add(cp);// 添加到场景,primitive是cesium的原生对象,
    }
    cp.setHeadingPitch(hpr.heading,-90);
    cp.setPosition(position);
    cp.setPolygonRotation(hpr.heading+90);
    setCameraView(position,hpr.heading);
  })
  });
  
  // 视角跟随效果，锁定在无人机正上方
  function setCameraView(position,heading,pitch){
    if(!position)return;// 无人机位置不存在
    const ctgc = Cesium.Cartographic.fromCartesian(position);
    let destination = Cesium.Cartographic.toCartesian(new Cesium.Cartographic(ctgc.longitude,ctgc.latitude,ctgc.height+1200));
    if(islock){
      viewer.camera.setView({
        destination:destination,
        orientation:{
          heading:Cesium.Math.toRadians(heading+90),// 锁定在无人机正前方
          pitch:Cesium.Math.toRadians(-90),// 锁定在正上方
          roll:0
        }
      })
    }
  }
  
  // ScanRoam 创建一个无人机飞行类
  function createProperty(positions, times) {
      times = times || 120; // 不设置事件和速度 则默认120s播放完成
      var distance = 0;// 总距离
      var speed;
      for (var i = 0; i < positions.length - 1; i++) {
        var oneP = positions[i];
        var secP = positions[i + 1];
        var dis = Cesium.Cartesian3.distance(oneP, secP);
        distance += dis;
      }
      speed = distance / times; // （米/秒）
      this.allDistance = distance;
      
      // 设置开始时间和结束时间
      this.startTime = this.viewer.clock.currentTime;
      this.endTime = Cesium.JulianDate.addSeconds(this.startTime, times, new Cesium.JulianDate());
      var property = new Cesium.SampledPositionProperty(); // 模型的property
      var oldTimes = 0;
      for (var i = 1; i < positions.length; i++) {
        var nowP = positions[i];
        var lastP = positions[i - 1];
        if (i == 1) { // 下标从1开始 此处加上第一个点
          property.addSample(this.startTime, positions[0]);
        }
        oldTimes += Cesium.Cartesian3.distance(nowP, lastP) / speed;
        var nowTime = Cesium.JulianDate.addSeconds(this.startTime, oldTimes, new Cesium.JulianDate());
        property.addSample(nowTime, nowP);
      }
   
      return {
        property
      }
    }
    function start() {
      this.viewer.clock.currentTime = this.startTime;
      this.viewer.clock.shouldAnimate = true;
      this.viewer.clock.multiplier = 1;
      let last_dis = Number.MAX_VALUE;
      // 绑定时间回调
      this.viewer.clock.onTick.addEventListener(function () {
        let isthan = Cesium.JulianDate.greaterThanOrEquals(this.viewer.clock.currentTime.clone(), this.endTime.clone());
        let nowP = this.property.getValue(this.viewer.clock.currentTime.clone());
        let nextP = this.positions[this.step + 1];
        if (nextP && nowP) {
          let dis = Cesium.Cartesian3.distance(nowP.clone(), nextP.clone());
          if (dis > last_dis) {
            this.step++;
            last_dis = Number.MAX_VALUE;
          } else {
            last_dis = dis;
          }
        } else {
          this.step = this.positions.length - 1;
        }
        if (isthan) { // 结束
          if (this.endFun) this.endFun();
          return;
        }
        let orientation = this.entity.orientation.getValue(this.viewer.clock.currentTime.clone());
        let hpr = this.orientation2Hpr(nowP.clone(), orientation)
        // 设置模型姿态
        if (this.flyingFun) this.flyingFun(nowP, hpr, this.step);
      
      }, this)
   
    }
    // 模型姿态
    function getGeometry(dis, fov, aspect) {
          let positions = new Float64Array(5 * 3);
          fov = Cesium.Math.toRadians(fov / 2);
          const tanfov = Math.tan(fov);
          const halfw = tanfov * dis;
          const halfh = halfw / aspect;
   
          // 点0 坐标
          positions[0] = 0.0;
          positions[1] = 0.0;
          positions[2] = 0.0;
   
          // 点1 坐标
          positions[3] = 1.0 * halfw;
          positions[4] = 1.0 * dis;
          positions[5] = 1.0 * halfh;
   
          // 点2 坐标
          positions[6] = -1.0 * halfw;
          positions[7] = 1.0 * dis;
          positions[8] = 1.0 * halfh;
   
          // 点3 坐标
          positions[9] = -1.0 * halfw;
          positions[10] = 1.0 * dis;
          positions[11] = -1.0 * halfh;
   
          // 点4 坐标
          positions[12] = 1.0 * halfw;
          positions[13] = 1.0 * dis;
          positions[14] = -1.0 * halfh;
   
          // 创建顶点属性中的坐标
          const attributes = new Cesium.GeometryAttributes({
              position: new Cesium.GeometryAttribute({
                  componentDatatype: Cesium.ComponentDatatype.DOUBLE,
                  componentsPerAttribute: 3,
                  values: positions
              })
          });
   
          // 点的索引
          const indices = new Uint16Array(18);
   
          indices[0] = 0;
          indices[1] = 4;
   
          indices[2] = 0;
          indices[3] = 1;
   
          indices[4] = 0;
          indices[5] = 2;
   
          indices[6] = 0;
          indices[7] = 3;
   
          indices[8] = 1;
          indices[9] = 4;
   
          indices[10] = 4;
          indices[11] = 1;
   
          indices[12] = 1;
          indices[13] = 2;
   
          indices[14] = 2;
          indices[15] = 3;
  
          indices[16] = 3;
          indices[17] = 4;
          // 创建几何体
          let geometry = new Cesium.Geometry({
            // attributes是一个GeometryAttributes对象，包含了几何体的顶点属性
              attributes: attributes,
              indices: indices,
              primitiveType: Cesium.PrimitiveType.LINES,
              boundingSphere: Cesium.BoundingSphere.fromVertices(positions)
          });
   
          return geometry;
      }
      // 更新矩形
      // function update(context, frameState, commandList) { ... }：定义了一个名为update的函数，
      // 接受三个参数：context（渲染上下文），frameState（帧状态），commandList（命令列表）。
      function update(context, frameState, commandList) {
        // 3var geometry = this.getGeometry(this.distance, this.fov, this.aspect);：调用getGeometry方法来获取一个几何体
        // 根据距离（this.distance）、视场角（this.fov）和纵横比（this.aspect）来创建或选择一个合适的几何体。
          var geometry = this.getGeometry(this.distance, this.fov, this.aspect);
          if (!geometry) {
              return;
          }
          if (this._primitive) {
              this._primitive.destroy();
              this._primitive = undefined;
          }
          let headingPitchRoll = new Cesium.HeadingPitchRoll(
              Cesium.Math.toRadians((this.heading || 0)),
              Cesium.Math.toRadians(0),
              Cesium.Math.toRadians(this.pitch || 0)
          );
          var hprmtx = Cesium.Transforms.headingPitchRollToFixedFrame(this.position.clone(), headingPitchRoll);
   
          this._primitive = new Cesium.Primitive({
              geometryInstances: new Cesium.GeometryInstance({
                  geometry: geometry,
                  attributes: {
                      color: Cesium.ColorGeometryInstanceAttribute.fromColor(this.outlineColor)
                  }
              }),
              appearance: new Cesium.PerInstanceColorAppearance({
                  translucent: false,
                  flat: true
              }),
              modelMatrix: hprmtx,
              asynchronous: false,
              show: this.coneVisible
          });
          this.updateRectangle(hprmtx);
          this._primitive.update(context, frameState, commandList);
      }
  </script>
  
  <style>
  * {
    margin: 0;
    padding: 0;
  }
  #cesiumContainer {
    width: 100%;
    height: 100%;
  }
  </style>
  