<script setup>
import { ref, watch } from 'vue'
// import { BorderBox7 } from '@kjgl77/datav-vue3';
import proChart from './echarts/proDetialCharts.vue'
import useLineStore from "@/store/editOrOnduty/line"
import MQTT from 'mqtt';
import droneDockLive from './dock2/dockLive.vue'
import drcCamera from './drcCamera.vue'
import { ipConfig, SN } from '@/types/ip_sn'
const uavOSDData = ref({
  bid: "00000000-0000-0000-0000-000000000000",
  data: {
    "67-0-0": {
      gimbal_pitch: 0,
      gimbal_roll: 0,
      gimbal_yaw: 0,
      payload_index: "67-0-0",
      thermal_current_palette_style: 0,
      thermal_gain_mode: 2,
      thermal_global_temperature_max: 0,
      thermal_global_temperature_min: 0,
      thermal_isotherm_lower_limit: -20,
      thermal_isotherm_state: 0,
      thermal_isotherm_upper_limit: 150,
      zoom_factor: 0.56782334384858046
    },
    activation_time: 0,
    attitude_head: 0,
    attitude_pitch: 0,
    attitude_roll: 0,
    battery: {
      batteries: [
        {
          capacity_percent: 0,
          firmware_version: "08.75.02.23",
          high_voltage_storage_days: 0,
          index: 0,
          loop_times: 0,
          sn: "4ERKMAR6G62Z85",
          sub_type: 0,
          temperature: 0,
          type: 0,
          voltage: 0
        }
      ],
      capacity_percent: 0,
      landing_power: 0,
      remain_flight_time: 0,
      return_home_power: 0
    },
    cameras: [
      {
        camera_mode: 0,
        ir_metering_mode: 0,
        ir_metering_point: {
          temperature: 0,
          x: 0.5,
          y: 0.5
        },
        ir_zoom_factor: 2,
        liveview_world_region: {
          bottom: 0.56915879249572754,
          left: 0.41490349173545837,
          right: 0.54797941446304321,
          top: 0.43733429908752441
        },
        payload_index: "67-0-0",
        photo_state: 0,
        photo_storage_settings: ["current", "vision", "ir"],
        record_time: 0,
        recording_state: 0,
        remain_photo_num: 0,
        remain_record_duration: 0,
        screen_split_enable: false,
        wide_calibrate_farthest_focus_value: 0,
        wide_calibrate_nearest_focus_value: 0,
        wide_exposure_mode: 1,
        wide_exposure_value: 16,
        wide_focus_mode: 0,
        wide_focus_state: 0,
        wide_focus_value: 0,
        wide_iso: 6,
        wide_max_focus_value: 0,
        wide_min_focus_value: 0,
        wide_shutter_speed: 33,
        zoom_calibrate_farthest_focus_value: 0,
        zoom_calibrate_nearest_focus_value: 0,
        zoom_exposure_mode: 1,
        zoom_exposure_value: 16,
        zoom_factor: 7,
        zoom_focus_mode: 0,
        zoom_focus_state: 0,
        zoom_focus_value: 0,
        zoom_iso: 6,
        zoom_max_focus_value: 0,
        zoom_min_focus_value: 0,
        zoom_shutter_speed: 33
      }
    ],
    distance_limit_status: {
      distance_limit: 5000,
      is_near_distance_limit: 0,
      state: 0
    },
    elevation: 0,
    exit_wayline_when_rc_lost: 0,
    firmware_version: "10.01.0017",
    gear: 1,
    height: 0,
    height_limit: 0,
    home_distance: 0,
    horizontal_speed: 0,
    is_near_height_limit: 0,
    maintain_status: {
      maintain_status_array: [
        {
          last_maintain_flight_sorties: 0,
          last_maintain_flight_time: 0,
          last_maintain_time: 0,
          last_maintain_type: 1,
          state: 0
        },
        {
          last_maintain_flight_sorties: 0,
          last_maintain_flight_time: 0,
          last_maintain_time: 0,
          last_maintain_type: 2,
          state: 0
        },
        {
          last_maintain_flight_sorties: 0,
          last_maintain_flight_time: 0,
          last_maintain_time: 0,
          last_maintain_type: 3,
          state: 0
        }
      ]
    },
    mode_code: 0,
    night_lights_state: 0,
    obstacle_avoidance: {
      downside: 1,
      horizon: 1,
      upside: 0
    },
    position_state: {
      gps_number: 0,
      is_fixed: 0,
      quality: 0,
      rtk_number: 0
    },
    rc_lost_action: 2,
    rth_altitude: 100,
    storage: {
      total: 60382000,
      used: 2000
    },
    total_flight_distance: 0,
    total_flight_sorties: 0,
    total_flight_time: 0,
    track_id: "",
    vertical_speed: 0,
    wind_direction: 0,
    wind_speed: 0
  },
  tid: "00000000-0000-0000-0000-000000000000",
  timestamp: 0,
  gateway: (import.meta.env.VITE_SN_M3T_GATEWAY || '')
});
const uavOSDData3TD = ref({
  bid: "c0ec2807-6b24-487c-87a5-865b1623669d",
  data: {
    activation_time: 1736729951,
    attitude_head: -175.9,
    attitude_pitch: -3.1,
    attitude_roll: 0.2,
    battery: {
      batteries: [
        {
          capacity_percent: 13,
          firmware_version: "26.03.00.48",
          high_voltage_storage_days: 1,
          index: 0,
          loop_times: 22,
          sn: "6Q7PMBJDA1016J",
          sub_type: 0,
          temperature: 42.8,
          type: 0,
          voltage: 13951
        }
      ],
      capacity_percent: 13,
      landing_power: 7,
      remain_flight_time: 0,
      return_home_power: 26
    },
    best_link_gateway: "",
    country: "CN",
    distance_limit_status: {
      distance_limit: 5000,
      is_near_distance_limit: 0,
      state: 0
    },
    elevation: 0,
    gear: 1,
    height: 25.604091644287109,
    height_limit: 120,
    home_distance: 0.091930456459522247,
    horizontal_speed: 0,
    is_near_area_limit: 1,
    is_near_height_limit: 0,
    latitude: 28.717631618660924,
    longitude: 115.81934371790467,
    maintain_status: {
      maintain_status_array: [
        {
          last_maintain_flight_sorties: 0,
          last_maintain_flight_time: 0,
          last_maintain_time: 0,
          last_maintain_type: 1,
          state: 0
        },
        {
          last_maintain_flight_sorties: 0,
          last_maintain_flight_time: 0,
          last_maintain_time: 0,
          last_maintain_type: 2,
          state: 0
        },
        {
          last_maintain_flight_sorties: 0,
          last_maintain_flight_time: 0,
          last_maintain_time: 0,
          last_maintain_type: 3,
          state: 0
        }
      ]
    },
    mode_code: 14,
    night_lights_state: 0,
    obstacle_avoidance: {
      downside: 1,
      horizon: 1,
      upside: 1
    },
    position_state: {
      gps_number: 32,
      is_fixed: 0,
      quality: 5,
      rtk_number: 39
    },
    rc_lost_action: 0,
    rid_state: true,
    rth_altitude: 50,
    storage: {
      total: 60397000,
      used: 50190000
    },
    total_flight_distance: 10890.120579032809,
    total_flight_sorties: 48,
    total_flight_time: 11858.219734948128,
    track_id: "",
    vertical_speed: 0,
    wind_direction: 0,
    wind_speed: 0
  },
  tid: "a63ed7fc-5689-406e-9155-9f5d38dd7b50",
  timestamp: 1749726529393,
  gateway: (import.meta.env.VITE_SN_DOCK2_GATEWAY || '')
});
// MQTT配置信息
const rcPlusTopic = 'thing/product/' + SN.M350RTK_gateway + '/osd'; 
const m350rtkTopic = 'thing/product/' + SN.M350RTK_device + '/osd'; 
const rcProTopic = 'thing/product/' + SN.M3T_gateway + '/osd'; 
const m3Topic =  'thing/product/'+ SN.M3T_device + '/osd'; 
const dockTopic = 'thing/product/' + SN.DOCK2_gateway + '/osd'; 
const dockDeviceTopic = 'thing/product/' + SN.DOCK2_device + '/osd'; 

const mqttTopics = [rcPlusTopic, m350rtkTopic,rcProTopic,m3Topic,dockTopic,dockDeviceTopic]; // 订阅的主题列表

// mqtt配置
const options = {
  username: (import.meta.env.LOCAL_MQTT_USERNAME || ''),
  password: (import.meta.env.LOCAL_MQTT_PASSWORD || ''),//密码
  clientId: 'mqttx_6b413e4c',
  connectTimeout: 600000,
  keepalive: 10,//心跳，单位秒
  clean: true,
  reconnectPeriod: 3000,//重连周期,3000毫秒
  resubscribe: true,//如果连接断开并重新连接，则会再次自动订阅已订阅的主题（默认true）
};

// 创建 MQTT 客户端实例
const client = MQTT.connect(`ws://${ipConfig.ip}:8083/mqtt`, options);

// 连接成功的处理
client.on('connect', () => {
  mqttTopics.forEach(topic => {
    client.subscribe(topic, (err) => {
      if (!err) {
        console.log("connect success")
      } else {
        console.log(err)
      }
    });
  });
});

// 接收到消息的处理
client.on('message', (topic, message) => {
  const priData = JSON.parse(message);
  if (topic === rcPlusTopic || topic === rcProTopic) {
    pilotOSDData.value = priData;
  } else if (topic === m350rtkTopic || topic === m3Topic) {
    uavOSDData.value = priData;
  } else if (topic === dockTopic || topic === dockDeviceTopic) {
    uavOSDData3TD.value = priData;
  }
});
// 重连的处理
client.on('reconnect', () => {
  console.log("reconnect")
});

// 错误的处理
client.on('error', (err) => {
  console.error('MQTT 错误:', err);
});
// 无人机类型
const value = ref('')
// 模块状态仓库获取
const lineStore = useLineStore()
const { toggleEdit } = lineStore
watch(value, (newValue) => {
  lineStore.droneType = newValue
});
</script>
<template>
<!-- <BorderBox7 style="position: absolute;top: 0px;right: 0px;font-family: 'Arial', sans-serif;background-color: rgba(49, 68, 83, 0.8);padding: 10px;width: 255px;height: 99.5%;border-radius: 8px;box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);overflow: hidden;z-index: 9;overflow-y: auto;"> -->
<div class="editShape">
  <div class="edit">
    <el-button type="primary" @click="toggleEdit">{{ lineStore.is_edit?"完成编辑":"编辑" }}</el-button>
  </div>
  <!-- 图表展示无人机数据等信息 -->
  <div class="chartsData">
    <div class="name">无人机数据</div>
    <div style="color: aqua;margin-left: 10%;">
      <proChart/>
    </div>
  </div>
  <div class="otherInfo">
    <!-- 经纬度位置信息 -->
    <div class="infoItem">
      <svg t="1726555965476" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="4377" width="20" height="20"><path d="M0 0h1024v1024H0z" fill="#1296db" fill-opacity="0" p-id="4378"></path><path d="M512 48.761905a463.238095 463.238095 0 1 0 0 926.47619 463.238095 463.238095 0 0 0 0-926.47619z m308.809143 231.619047H673.889524c-17.993143-60.220952-42.569143-109.81181-71.68-143.750095a386.535619 386.535619 0 0 1 218.599619 143.798857z m-193.097143 231.716572c0 55.393524-4.33981 107.910095-11.995429 154.38019H408.380952a947.833905 947.833905 0 0 1-12.141714-154.38019c0-55.442286 4.291048-107.958857 11.995429-154.428953h207.384381c7.801905 46.421333 12.141714 98.889143 12.141714 154.428953zM512 164.668952c34.279619 0 65.097143 44.81219 86.308571 115.809524H425.691429c21.211429-71.094857 52.028952-115.809524 86.308571-115.809524z m-90.209524-27.940571c-29.013333 33.792-53.638095 83.529143-71.533714 143.750095H203.239619A386.29181 386.29181 0 0 1 421.790476 136.728381zM158.134857 666.477714a385.462857 385.462857 0 0 1-0.097524-308.809143h174.08a894.537143 894.537143 0 0 0-13.06819 154.428953c0 54.467048 4.632381 106.496 13.165714 154.38019h-174.08z m45.007238 77.190096h147.017143c17.944381 60.220952 42.569143 109.81181 71.533714 143.750095a386.535619 386.535619 0 0 1-218.550857-143.750095z m308.809143 115.760761c-34.279619 0-65.097143-44.81219-86.308571-115.858285h172.617143c-21.357714 71.143619-52.028952 115.858286-86.308572 115.858285z m90.209524 27.940572c29.110857-33.792 53.638095-83.529143 71.533714-143.798857h147.017143a386.29181 386.29181 0 0 1-218.502095 143.798857z m89.575619-220.891429c8.484571-47.88419 13.165714-99.961905 13.165714-154.38019 0-54.51581-4.681143-106.544762-13.165714-154.428953h174.08c20.577524 47.299048 32.134095 99.474286 32.134095 154.428953a385.121524 385.121524 0 0 1-32.182857 154.38019h-174.08z" fill="#1296db" p-id="4379"></path></svg>
      <div class="item">经度:{{ uavOSDData3TD.data.longitude.toFixed(7) }}</div>
      <div class="item">维度:{{ uavOSDData3TD.data.latitude.toFixed(7) }}</div>
    </div>
    <!-- 垂直速度和水平速度 -->
    <div class="infoItem">
      <svg t="1726556013229" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="5551" width="20" height="20"><path d="M828.48 854.72a32 32 0 1 1-44.8-45.44A378.24 378.24 0 0 0 896 540.48a384 384 0 0 0-768 0 378.24 378.24 0 0 0 112.32 268.8 32 32 0 0 1 0 45.12 32 32 0 0 1-45.44 0A443.84 443.84 0 0 1 512 96a448 448 0 0 1 448 444.48 441.6 441.6 0 0 1-131.52 314.24z" p-id="5552" fill="#1296db"></path><path d="M96 608a32 32 0 0 1 0-64h64a32 32 0 0 1 0 64z m768 0a32 32 0 0 1 0-64h64a32 32 0 0 1 0 64zM201.28 278.72a32 32 0 1 1 45.44-45.44l32 32a32 32 0 0 1-45.44 45.44z m544 544a32 32 0 0 1 45.44-45.44l32 32a32 32 0 0 1-45.44 45.44z m32-589.44a32 32 0 1 1 45.44 45.44l-32 32a32 32 0 0 1-45.44-45.44z m-544 544a32 32 0 0 1 45.44 45.44l-32 32a32 32 0 0 1-45.44-45.44zM480 160a32 32 0 0 1 64 0v64a32 32 0 0 1-64 0z m117.76 345.92l-32 8.64a459.2 459.2 0 0 0-68.8 22.08 41.92 41.92 0 0 0-12.16 53.44 28.48 28.48 0 0 0 41.28 13.44 662.72 662.72 0 0 0 70.08-75.2l7.68-8.64 16-19.2z m-48.64-53.44l32-8.64c25.28-6.4 52.16-12.8 79.04-18.88l25.92-6.08 10.24-2.24a32 32 0 0 1 32 51.2c0 1.6-3.2 4.48-6.4 8l-16.96 21.12c-17.92 21.76-35.84 43.52-53.12 64l-7.68 8.96a542.08 542.08 0 0 1-84.48 87.68 92.48 92.48 0 0 1-132.16-37.76 105.92 105.92 0 0 1 34.56-137.28 387.84 387.84 0 0 1 87.04-30.08z" p-id="5553" fill="#1296db"></path></svg>
      <div class="item">垂直速度:{{ uavOSDData3TD.data.vertical_speed }} m/s</div>
      <div class="item">水平速度:{{ uavOSDData3TD.data.horizontal_speed }} m/s</div>
    </div>
    <!-- 电池电量和电池温度 -->
    <div class="infoItem" v-for="battery in uavOSDData3TD.data.battery.batteries" :key="battery.sn">
        <svg t="1726556047014" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="6698" width="20" height="20"><path d="M757.76 954.368H266.24l-40.96-40.96v-737.28l40.96-40.96h81.92v81.92h-40.96v655.36h409.6v-655.36h-40.96v-81.92h81.92l40.96 40.96v737.28z" fill="#1296db" p-id="6699"></path><path d="M625.664 266.24h-81.92V151.552h-68.608V266.24h-81.92V110.592l40.96-40.96h150.528l40.96 40.96z" fill="#1296db" p-id="6700"></path><path d="M370.688 729.088h277.504v61.44H370.688zM370.688 598.016h277.504v61.44H370.688zM370.688 466.944h277.504v61.44H370.688z" fill="#1296db" p-id="6701"></path></svg>
        <div class="item">电池电量:{{ battery.capacity_percent }} %</div>
        <div class="item">电池温度:{{ battery.temperature }} ℃</div>
    </div>
    <div class="infoItem" >
      <svg t="1734488099935" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="5513" width="16" height="16"><path d="M85.33 256v640h853.33V256H85.33z m768 554.67H170.67V341.33h682.67v469.34zM170.67 128H384v85.33H170.67z" p-id="5514" fill="#1296db"></path><path d="M554.67 469.33h260.27v85.33H554.67zM298.67 640H384v-85.33h85.33v-85.34H384V384h-85.33v85.33h-89.6v85.34h89.6zM640 128h213.33v85.33H640z" p-id="5515" fill="#1296db"></path></svg>
        <div class="item">强制降落电量:{{ uavOSDData3TD.data.battery.landing_power }}%</div>
        <div class="item">返航所需电量:{{ uavOSDData3TD.data.battery.return_home_power }}%</div>
    </div>
    <!-- GPS和RTK -->
    <div class="infoItem">
      <svg t="1726556087694" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="7791" width="20" height="20"><path d="M606.5 576h31v320h-31z" fill="#1296db" p-id="7792"></path><path d="M648.7 588.95l-9.1-8.65c-3.8-3.65-12.05-1.8-18.4 4.15l-32.35 30.25c-6.35 5.95-8.4 13.7-4.55 17.35l9.1 8.65c3.8 3.65 12.05 1.8 18.4-4.15l32.35-30.25c6.35-5.95 8.4-13.75 4.55-17.35zM622 664.5l-234 231.5h468.5l-234-231.5h-0.5z m-14 58l-127.5 126.5-21.5 21h326.5l-21.5-21-127.5-126.5-14-14-14 14h-0.5z" fill="#1296db" p-id="7793"></path><path d="M622 687m-44 0a44 44 0 1 0 88 0 44 44 0 1 0-88 0Z" fill="#1296db" p-id="7794"></path><path d="M611 152.5L401 363l-210 210.5-11 11 10 11.5c3.5 4 7.5 8 12 12.5 56.5 56.5 129 85.5 202 87.5s147-23.5 206-77c4-3.5 8-7.5 12.5-12 61-61 93-142.5 95-224.5s-25.5-165-83-229l-11.5-12.5-12 12v-0.5z" fill="#1296db" p-id="7795"></path><path d="M408 356l-6.5 6.5-210 210.5-11 11 10 11.5c3.5 4 7.5 8 12 12.5 56.5 56.5 129 85.5 202 87.5s147-23.5 206-77c4-3.5 8-7.5 12.5-12 6-6 11.5-12 17-18.5L408 356z" fill="#1296db" p-id="7796"></path><path d="M611 152.5L408 356l232 232c50-58.5 76-132 77.5-206 2-82-25.5-165-83-229l-11.5-12.5-12 12z" fill="#1296db" p-id="7797"></path><path d="M181.107776 582.68094a73.05 311.9 44.959 1 0 440.777458-441.408737 73.05 311.9 44.959 1 0-440.777458 441.408737Z" fill="#1296db" p-id="7798"></path><path d="M627.5 136c-17-17-58-5.5-110.5 27-49.5 31-111 80.5-172.5 142S233.5 428 202.5 477.5c-32.5 52.5-44 93.5-27 110.5s58 5.5 110.5-27c49.5-31 111-80.5 172.5-142s111-123 142-172.5c32.5-52.5 44-93.5 27-110.5z m-102.5 40c46-28.5 80.5-40.5 92-29s-0.5 45.5-29 92c-30 49-79 109.5-139.5 170s-121 109.5-169.5 140c-46 28.5-80.5 40.5-92 29s0.5-45.5 29-92c30-49 79-109.5 139.5-170s121-109.5 169.5-140z" fill="#1296db" p-id="7799"></path><path d="M308.5 297l129.5 120 22.5-22.5-127.5-118.5z" fill="#1296db" p-id="7800"></path><path d="M255.5 222.5c-9.5 9.5-14 22-14 34.5s5 25 14.5 34.5 22 14 34.5 14.5c12.5 0 25-4.5 34.5-14s14-22 14-34.5-5-25-14.5-34.5-22-14-34.5-14-25 4.5-34.5 14v-0.5z" fill="#1296db" p-id="7801"></path></svg>
      <div class="item">GPS数:{{ uavOSDData3TD.data.position_state.gps_number }}</div>
      <div class="item">RTK数:{{ uavOSDData3TD.data.position_state.rtk_number }}</div>
    </div>
    <!-- 风速和风向 -->
    <div class="infoItem">
      <svg t="1726556547635" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="1500" width="20" height="20"><path d="M614.4 275.114667a170.666667 170.666667 0 1 0-341.333333 0h68.266666a102.4 102.4 0 1 1 102.4 102.4H34.133333v68.266666h409.6a170.666667 170.666667 0 0 0 170.666667-170.666666z m341.333333 449.536H34.133333v68.266666h204.8v102.4h68.266667v-102.4h136.533333v102.4h68.266667v-102.4h136.533333v102.4h68.266667v-102.4h156.672l-78.165333 79.872L843.434667 921.6l136.533333-138.24a34.133333 34.133333 0 0 0 7.509333-37.546667 34.133333 34.133333 0 0 0-31.744-21.162666z m34.133334-276.48a170.666667 170.666667 0 1 0-341.333334 0h68.266667a102.4 102.4 0 1 1 102.4 102.4H34.133333v68.266666h785.066667a170.666667 170.666667 0 0 0 170.666667-170.666666z" p-id="1501" fill="#1296db"></path></svg>
      <div class="item">风速:{{ uavOSDData3TD.data.wind_speed }} m/s</div>
      <div class="item">风向:{{ uavOSDData3TD.data.wind_direction }}</div>
    </div>
    <!-- 无人机姿态 -->
    <div class="infoItem" >
      <svg t="1726556572343" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="2903" width="20" height="20"><path d="M340.646247 809.170299a138.258827 138.258827 0 1 1-114.42899-114.42899c14.861465-15.94854 28.392693-31.367847 40.407737-46.057668a193.098921 193.098921 0 0 0-198.82037 46.086275c-75.208454 75.208454-75.208454 197.590258 0 272.813016s197.604562 75.222757 272.827319 0a193.098921 193.098921 0 0 0 46.100579-198.748852c-14.718429 11.986437-30.166342 25.489058-46.086275 40.336219zM764.805905 641.689169C776.620699 656.53633 789.96598 672.012851 804.61289 688.004302A138.273131 138.273131 0 1 1 689.840613 802.848097c-15.991451-14.632607-31.467972-27.963584-46.329437-39.764074A193.098921 193.098921 0 0 0 689.840613 960.888836c75.222757 75.222757 197.618866 75.222757 272.82732 0s75.222757-197.604562 0-272.827319a193.098921 193.098921 0 0 0-197.862028-46.372348zM692.815767 227.856726a138.273131 138.273131 0 1 1 114.700759 114.672152c-15.247663 16.520685-28.535729 31.925688-40.050147 46.229312a193.098921 193.098921 0 0 0 198.233922-46.272223c75.222757-75.222757 75.222757-197.604562 0-272.827319s-197.618866-75.222757-272.827319 0a193.098921 193.098921 0 0 0-46.243616 198.334047c13.946033-11.256952 29.322429-24.530715 46.186401-40.135969zM258.285981 374.940889c-12.444153-14.775643-26.204239-30.03761-41.122918-45.771596a138.258827 138.258827 0 1 1 113.828238-113.785327c15.648164 14.904376 30.995953 28.607247 45.771596 41.122919a193.098921 193.098921 0 0 0-45.685775-200.093393C255.854365-18.809265 133.42965-18.809265 58.249803 56.413492s-75.222757 197.604562 0 272.827319a193.184742 193.184742 0 0 0 200.036178 45.700078zM518.340165 460.176183a56.32767 56.32767 0 1 0 39.90711 16.492078 56.012991 56.012991 0 0 0-39.90711-16.492078z" fill="#1296db" p-id="2904"></path><path d="M787.949169 845.344163c3.204012 3.418566 11.056701 12.31542 12.701617 13.946034l0.815307 0.786699a8.010029 8.010029 0 0 0 1.430362 1.30163c19.195463 17.264474 46.815761 18.594711 62.935945 2.417312 15.133234-15.133234 14.947287-40.393433 0.615056-59.317128a169.998568 169.998568 0 0 0-12.243902-12.172383c-1.587702-1.344541-2.860725-2.517438-3.475781-3.003761-44.126679-40.879757-188.135563-180.726286-185.303445-262.657443 0.114429-3.418566 0-17.779404 0-21.927455-0.400501-82.202926 141.605875-220.075555 185.346356-260.612025 0.543538-0.486323 1.888078-1.65922 3.475781-3.018065a167.052022 167.052022 0 0 0 12.243902-12.15808c14.303624-18.923694 14.518178-44.183894-0.615056-59.317128-16.120184-16.120184-43.740481-14.847161-62.935945 2.417313a8.010029 8.010029 0 0 0-1.430362 1.30163c-0.271769 0.271769-0.543538 0.51493-0.815307 0.772395-1.644917 1.644917-9.497606 10.541771-12.701618 13.974641-43.068211 46.129187-170.59932 175.534071-251.228847 181.656021-6.350809 0.486323-28.06371 0.386198-33.370354 0.171644-82.546213-3.246923-217.415081-142.106502-257.350799-185.289142-0.500627-0.543538-1.65922-1.888078-3.018064-3.475781a164.262815 164.262815 0 0 0-12.15808-12.243902c-18.923694-14.303624-44.183894-14.518178-59.317128 0.600752-16.120184 16.134488-14.861465 43.754785 2.417312 62.935945a8.6823 8.6823 0 0 0 1.30163 1.430362l0.772396 0.801003c1.644917 1.65922 10.541771 9.497606 13.960336 12.701618C234.899556 289.362308 358.826153 411.443737 370.869804 492.259211c1.30163 8.696603 1.215808 44.212501-1.115683 55.226292-17.164348 80.729652-135.998855 197.733295-179.810854 238.627355-3.418566 3.218315-12.31542 11.056701-13.960337 12.701617l-0.772395 0.815307a8.010029 8.010029 0 0 0-1.30163 1.430362c-17.278777 19.195463-18.594711 46.815761-2.417313 62.935945 15.133234 15.133234 40.393433 14.96159 59.317128 0.615056a167.052022 167.052022 0 0 0 12.15808-12.243902c1.358844-1.587702 2.517438-2.860725 3.032368-3.475781C285.048061 806.724379 414.467249 673.343088 497.385356 664.031429c7.480795-0.843914 33.956803-0.815307 40.865453-0.15734C618.966158 671.483617 745.152726 799.572567 787.949169 845.344163zM580.246248 578.409937a87.552481 87.552481 0 1 1 0-123.812167 86.980336 86.980336 0 0 1 0 123.812167z" fill="#1296db" p-id="2905"></path></svg>
      <div class="item">俯仰角:{{ uavOSDData3TD.data.attitude_pitch }}°</div>
      <div class="item">偏航角:{{ uavOSDData3TD.data.attitude_head }}°</div>
      <div class="item">滚角:{{ uavOSDData3TD.data.attitude_roll }}°</div>
    </div>
    <!-- 云台俯仰角，偏航角，滚角 -->
    <div class="infoItem" v-if="uavOSDData.data['67-0-0']">
      <svg t="1726556688672" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="6377" width="20" height="20"><path d="M860.414581 207.449017 509.333781 207.449017c0-52.808332-43.003528-95.81186-95.81186-95.81186l-63.817235 0c-52.808332 0-95.81186 43.003528-95.81186 95.81186L158.424996 207.449017c-52.808332 0-95.81186 43.003528-95.81186 95.81186l0 510.53788c0 52.808332 43.003528 95.81186 95.81186 95.81186l701.989585 0c52.808332 0 95.81186-43.003528 95.81186-95.81186L956.22644 303.260877C956.054426 250.452545 913.050899 207.449017 860.414581 207.449017zM509.333781 749.981522c-105.616664 0-191.451705-85.835041-191.451705-191.451705s85.835041-191.451705 191.451705-191.451705 191.451705 85.835041 191.451705 191.451705S614.950445 749.981522 509.333781 749.981522zM812.422644 430.895347c-26.490173 0-47.819923-21.501764-47.819923-47.819923s21.501764-47.819923 47.819923-47.819923c26.490173 0 47.819923 21.501764 47.819923 47.819923S838.912817 430.895347 812.422644 430.895347z" fill="#1296db" p-id="6378"></path></svg>
      <!-- M350RTK无负载 -->
      <div class="item">俯仰角:{{ uavOSDData.data['67-0-0'].gimbal_pitch }}°</div>
      <div class="item">偏航角:{{ uavOSDData.data['67-0-0'].gimbal_yaw }}°</div>
      <div class="item">滚角:{{ uavOSDData.data['67-0-0'].gimbal_roll }}°</div>
    </div>
    <!-- 绝对高度和相对起飞高度 -->
    <div class="infoItem">
      <svg t="1726556644942" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="5196" width="20" height="20"><path d="M701.805629 64.219875c0 19.162963 9.142982 36.569929 24.136953 47.980906V911.798219a62.902877 62.902877 0 0 0-24.136953 47.981906c0 35.399931 31.231939 64.218875 69.631864 64.218875 38.472925 0 69.704864-28.817944 69.704864-64.219875 0-19.162963-9.142982-36.569929-24.136953-47.980906V112.199781a62.902877 62.902877 0 0 0 24.136953-47.981906C841.142357 28.819944 809.909418 0 771.437493 0c-38.399925 0-69.631864 28.817944-69.631864 64.219875zM182.857643 1.827996v1019.755009h320.365374V1.829996H182.857643zM313.783387 896.728249v59.977882H182.857643V896.728249h130.925744z m72.849858-137.946731v59.976883H182.857643v-59.976883h203.775602z m-72.849858-137.289732v59.977883H182.857643v-59.976883h130.925744z m72.922858-138.01973v59.976883H182.857643v-59.976883h203.775602z m-72.922858-137.946731v59.976883H182.857643v-59.976883h130.925744z m72.922858-137.361732v59.976883H182.857643v-59.976883h203.775602zM313.783387 70.216863v59.976883H182.857643V70.216863h130.925744z" p-id="5197" fill="#1296db"></path></svg>
      <div class="item">绝对高度:{{ uavOSDData.data.height.toFixed(4) }} m</div>
      <div class="item">相对起飞高度:{{ uavOSDData.data.elevation.toFixed(3) }} m</div>
    </div>
  </div>
  <div class="stream">
    <div class="infoItem" v-for="camera in uavOSDData.data.cameras" :key="camera.payload_index">
      <svg t="1734488170271" class="icon" viewBox="0 0 1024 1024" version="1.1" xmlns="http://www.w3.org/2000/svg" p-id="6935" width="16" height="16"><path d="M890.88 913.408H133.12c-66.56 0-121.856-54.272-121.856-121.856v-522.24c0-66.56 54.272-121.856 121.856-121.856h757.76c66.56 0 121.856 54.272 121.856 121.856v522.24c0 67.584-54.272 121.856-121.856 121.856z m-757.76-706.56c-34.816 0-62.464 27.648-62.464 62.464v522.24c0 34.816 27.648 62.464 62.464 62.464h757.76c34.816 0 62.464-27.648 62.464-62.464v-522.24c0-34.816-27.648-62.464-62.464-62.464H133.12z" fill="#1296db" p-id="6936"></path><path d="M408.576 795.648c-138.24 0-249.856-112.64-249.856-249.856s112.64-249.856 249.856-249.856c138.24 0 249.856 112.64 249.856 249.856S546.816 795.648 408.576 795.648z m0-441.344c-105.472 0-191.488 86.016-191.488 191.488 0 105.472 86.016 191.488 191.488 191.488s191.488-86.016 191.488-191.488c0-105.472-86.016-191.488-191.488-191.488z" fill="#1296db" p-id="6937"></path><path d="M835.584 368.64H688.128c-24.576 0-44.032-19.456-44.032-44.032s19.456-44.032 44.032-44.032h147.456c24.576 0 44.032 19.456 44.032 44.032S860.16 368.64 835.584 368.64z" fill="#1296db" p-id="6938"></path></svg>
      <div class="item">拍摄状态:{{ camera.recording_state }}</div>
      <div class="item">剩余拍照张数:{{ camera.remain_photo_num }}</div>
      <div class="item">剩余拍照时长:{{ camera.remain_record_duration }}</div>
    </div>
  </div>
  <div class="infoItem" >
    <div class="name">机场直播</div>
    <droneDockLive/>
  </div>
  <div class="camera">
    <div class="name">云台控制</div>
    <drcCamera/>
  </div>
<!-- </BorderBox7> -->
</div>
</template>
<style scoped>
.editShape {
    position: absolute;
    top: 0px;
    right: 0px;
    font-family: 'Arial', sans-serif;
    background-color: rgba(49, 68, 83, 0.8);
    padding: 10px;
    width: 265px;
    height: 99%;
    border-radius: 8px;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
    overflow: hidden;
    overflow-y: auto;
    z-index: 6;
}
.infoItem {
    display: flex;
    justify-content: space-between;
    background-color: rgba(255, 255, 255, 0.5);
    margin: 8px 0;
    padding: 5px;
    border-radius: 5px;
}

.item {
    flex: 1;
    text-align: center;
    font-size: 10px;
}
.name {
    font-size: 12px;
    color: #fff;
    font-weight: bold;
    text-align: left;
    margin: 5px;
}
.camera {
    text-align: center;
    margin-top: 10px;
}
.el-button {
    width: 100%;
    margin: 5px 0;
}

.el-select {
    width: 100%;
}

.el-option {
    text-align: left;
}

.el-radio-button {
    margin: 3px 0;
}

.el-radio-button__inner {
    border-radius: 4px;
}

.el-radio-button__orig-radio:checked + .el-radio-button__inner {
    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.2);
}

.el-radio-button:first-child .el-radio-button__inner {
    border-radius: 4px 4px 0 0;
}

.el-radio-button:last-child .el-radio-button__inner {
    border-radius: 0 0 4px 4px;
}

.el-radio-button__inner::after {
    content: '';
    position: absolute;
    top: 50%;
    left: 0;
    width: 100%;
    height: 2px;
    background-color: #fff;
    transform: translateY(-50%);
}

.el-radio-button:first-child .el-radio-button__inner::after {
    display: none;
}

.el-radio-button__inner:hover {
    background-color: rgba(255, 255, 255, 0.9);
}

.el-radio-button__orig-radio:disabled + .el-radio-button__inner {
    background-color: rgba(255, 255, 255, 0.5);
    color: #ccc;
}

.el-radio-button__orig-radio:disabled + .el-radio-button__inner:hover {
    background-color: rgba(255, 255, 255, 0.5);
}

.el-radio-button__inner {
    padding: 5px 10px;
    border: none;
}

.el-radio-button:first-child .el-radio-button__inner {
    border-top: none;
}

.el-radio-button:last-child .el-radio-button__inner {
    border-bottom: none;
}

.el-radio-button__inner {
    border: 1px solid #dcdfe6;
}

.el-radio-button__inner:hover {
    border-color: #409eff;
}
</style>
