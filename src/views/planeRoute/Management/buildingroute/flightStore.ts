// import { ar } from 'element-plus/es/locales.mjs'
import { number } from 'echarts'
import { defineStore } from 'pinia'

export const useFlightStore = defineStore('flight', {
  state: () => ({
    gsd: 0.8,
    gsdIr: 2.04,
    distance: 6,
    takeOffSecurityHeight: 20,
    flySpeed: 5,
    globalTransitionalSpeed: 15,
    lateralOverlap: 70,
    forwardOverlap: 80,
    coverage: 100,
    coverAngle: 0,
    photoMode: 'time',
    routeDirection: 'horizontal',
    startPos: 'bottom',
    finishAction: 'rth',
    selectedCam: 'vis',
    areaTopHeight: 100,
    areaBottomHeight: 0,
    // 存储已转换为 WGS84 (度) 的航线坐标: [[lon, lat, height], ...]
    routeWgs84: [] as Array<[number, number, number]>,
  }),
  actions: {
    setGsd(v: number) { this.gsd = v },
    setGsdIr(v: number) { this.gsdIr = v },
    setDistance(v: number) { this.distance = v },
    settakeOffSecurityHeight(v: number) { this.takeOffSecurityHeight = v },
    setFlySpeed(v: number) { this.flySpeed = v },
    setglobalTransitionalSpeed(v: number) { this.globalTransitionalSpeed = v },
    setLateralOverlap(v: number) { this.lateralOverlap = v },
    setForwardOverlap(v: number) { this.forwardOverlap = v },
    setCoverage(v: number) { this.coverage = v },
    setCoverAngle(v: number) { this.coverAngle = v },
    setPhotoMode(v: string) { this.photoMode = v },
    setRouteDirection(v: string) { this.routeDirection = v },
    setStartPos(v: string) { this.startPos = v },
    setFinishAction(v: string) { this.finishAction = v },
    setSelectedCam(v: string) { this.selectedCam = v },
    setAreaTopHeight(v: number) { this.areaTopHeight = v },
    setAreaBottomHeight(v: number) { this.areaBottomHeight = v },
    setRouteWgs84(v: Array<[number, number, number]>) { this.routeWgs84 = v },
    createwaylinetemplate() {
      const wayline: any = JSON.stringify({
        waypoints: this.routeWgs84.map((coordinates, index) => ({ coordinates, index })),
        globalTransitionalSpeed: this.globalTransitionalSpeed,
        takeOffSecurityHeight: this.takeOffSecurityHeight,
        autoFlightSpeed:this.globalTransitionalSpeed,
        isBuildingWayline:true,
      }) 
      console.log('wayline template created',wayline)
      return wayline
    }
  }
})