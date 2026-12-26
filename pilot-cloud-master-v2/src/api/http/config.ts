import { ipConfig } from "@/types/ip_sn"

export const CURRENT_CONFIG = {

  // license
  appId: (import.meta.env.VITE_DJI_APP_ID || ''), // You need to go to the development website to apply.
  appKey: (import.meta.env.VITE_DJI_APP_KEY || ''), // You need to go to the development website to apply.
  appLicense: (import.meta.env.VITE_DJI_LICENSE || ''), // You need to go to the development website to apply.

  // http
  baseURL: '/api', // This url must end with "/". Example: 'http://192.168.1.1:6789/'
  // baseURL: `http://${ipConfig.ip}:6789`, // This url must end with "/". Example: 'http://192.168.1.1:6789/'
  websocketURL: `ws://${ipConfig.ip}:6789/api/v1/ws`, // Example: 'ws://192.168.1.1:6789/api/v1/ws'

  // livestreaming
  // RTMP  Note: This IP is the address of the streaming server. If you want to see livestream on web page, you need to convert the RTMP stream to WebRTC stream.
  rtmpURL: `rtmp://${ipConfig.ip}:1935/live/`, // Example: 'rtmp://192.168.1.1/live/'
  // map
  amapKey: (import.meta.env.VITE_AMAP_KEY || ''),
}
