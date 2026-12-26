import { fromDrawing } from '../../inspectionFlight'
import { points, sketch } from '../../inspectionSession'

// WGS84 sample over the same Nanchang neighborhood as the original ArcGIS page.
const sample = {
  polygon: false,
  coords: [
    [115.8222603,28.7137319], [115.8229577,28.7161596], [115.823301,28.7160843],
    [115.8226144,28.713619], [115.8230757,28.7137884], [115.8237301,28.715962],
    [115.8240735,28.7158773], [115.8237194,28.7146729], [115.8241164,28.7145788],
    [115.824449,28.7158302], [115.8246099,28.7157644],
  ],
}

export function createInspectionSketch(modules, instances, lineStore) {
  const { Graphic, webMercatorUtils } = modules
  const routes = new modules.GraphicsLayer({ title:'巡检航线' })
  instances.map.add(routes,0)
  const symbol = { type:'simple-line', color:'#16eff5', width:2.5 }
  const boundary = { type:'simple-fill', color:[20,190,213,0.09],
    outline: { type:'simple-line', color:'#ff923e', width:1.5 } }

  function clear() {
    points.value = []
    sketch.value = undefined
    routes.removeAll()
    lineStore.pointList = []
    lineStore.lineLength = 0
  }
  function planGraphic(graphic) {
    const geometry = graphic.geometry
    const geographic = geometry.spatialReference.isWebMercator
      ? webMercatorUtils.webMercatorToGeographic(geometry) : geometry
    if (!geographic || geographic.spatialReference.wkid !== 4326) throw new Error('无法转换航线坐标')
    const polygon = geographic.type === 'polygon'
    const parts = polygon ? geographic.rings : geographic.paths
    if (parts?.length !== 1) throw new Error('请绘制单条航线或不带孔的巡检范围')
    const coords = parts[0].map(([x,y]) => [x,y])
    const path = fromDrawing(coords, polygon, lineStore.globalRouteHeight || 100)
    const line = path.map(({longitude,latitude}) => [longitude,latitude])
    const flightLine = { type:'polyline', paths:[line], spatialReference:{wkid:4326} }
    const distance = line.slice(1).reduce((sum, [lon,lat], i) => {
      const [x,y] = line[i]
      return sum + 111.32 * Math.hypot((lon-x)*Math.cos((lat+y)*Math.PI/360), lat-y)
    },0)
    for (const other of instances.graphicsLayer.graphics.toArray()) {
      if (other !== graphic && other.geometry.type !== 'point') instances.graphicsLayer.remove(other)
    }
    routes.removeAll()
    graphic.symbol = polygon ? boundary : symbol
    routes.add(new Graphic({ geometry:flightLine, symbol:{ type:'simple-line', color:'#f8ffff', width:4.2 } }))
    if (polygon) routes.add(new Graphic({ geometry:flightLine, symbol }))
    sketch.value = { polygon, coords }
    points.value = path
    lineStore.pointList = line
    lineStore.lineLength = distance
  }
  function restore() {
    const { polygon, coords } = sketch.value || sample
    const shape = polygon ? { type:'polygon', rings:[coords] } : { type:'polyline', paths:[coords] }
    const graphic = new Graphic({geometry:{...shape, spatialReference:{wkid:4326}}})
    graphic.geometry = webMercatorUtils.geographicToWebMercator(graphic.geometry)
    instances.graphicsLayer.add(graphic)
    planGraphic(graphic)
    return graphic
  }
  return { clear, planGraphic, restore }
}
