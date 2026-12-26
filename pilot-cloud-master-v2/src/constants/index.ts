import { CURRENT_CONFIG } from '@/api/http/config'

export const AMapConfig = {
  key: CURRENT_CONFIG.amapKey,
  version: '2.0',
  plugins: [
    'AMap.Scale',
    'AMap.ToolBar',
    'AMap.ControlBar',
    'AMap.ElasticMarker',// 灵活点标记
    'AMap.MapType',
    'AMap.Geocoder',// 地理编码与逆地理编码
    'AMap.CircleEditor',
    'AMap.PolygonEditor',
    'AMap.PolylineEditor',
    'AMap.PolyEditor',// 折线、多边形编辑插件
    'AMap.RangingTool',// 测距工具
    'AMap.Weather',
    'AMap.MouseTool',
    'AMap.MoveAnimation'
  ]
}
