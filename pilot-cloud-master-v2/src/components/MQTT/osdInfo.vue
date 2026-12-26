<template>
    <div class="uav-osd-data">
      <h1>UAV OSD Data</h1>
        <h2>General Information</h2>
          <div>Activation Time: {{ uavOSDData.data.activation_time }}</div>
          <div>Attitude Head: {{ uavOSDData.data.attitude_head }}</div>
          <div>Attitude Pitch: {{ uavOSDData.data.attitude_pitch }}</div>
          <div>Attitude Roll: {{ uavOSDData.data.attitude_roll }}</div>
          <div>elevation:{{ uavOSDData.data.elevation }}</div>
          <div>Elevation: {{ uavOSDData.data.elevation }}</div>
        <div>Exit Wayline When RC Lost: {{ uavOSDData.data.exit_wayline_when_rc_lost }}</div>
        <div>Firmware Version: {{ uavOSDData.data.firmware_version }}</div>
        <div>Gear: {{ uavOSDData.data.gear }}</div>
        <div>Height: {{ uavOSDData.data.height }}</div>
        <div>Height Limit: {{ uavOSDData.data.height_limit }}</div>
        <div>Home Distance: {{ uavOSDData.data.home_distance }}</div>
        <div>Horizontal Speed: {{ uavOSDData.data.horizontal_speed }}</div>
        <div>Is Near Height Limit: {{ uavOSDData.data.is_near_height_limit }}</div>
        <div>Latitude: {{ uavOSDData.data.latitude }}</div>
        <div>Longitude: {{ uavOSDData.data.longitude }}</div>
  
        <h2>Maintain Status</h2>
        <div v-for="status in uavOSDData.data.maintain_status.maintain_status_array" :key="status.last_maintain_type">
          <div>Last Maintain Flight Sorties: {{ status.last_maintain_flight_sorties }}</div>
          <div>Last Maintain Flight Time: {{ status.last_maintain_flight_time }}</div>
          <div>Last Maintain Time: {{ status.last_maintain_time }}</div>
          <div>Last Maintain Type: {{ status.last_maintain_type }}</div>
          <div>State: {{ status.state }}</div>
        </div>
  
        <div>Mode Code: {{ uavOSDData.data.mode_code }}</div>
        <div>Night Lights State: {{ uavOSDData.data.night_lights_state }}</div>
  
        <h2>Obstacle Avoidance</h2>
        <div>Downside: {{ uavOSDData.data.obstacle_avoidance.downside }}</div>
        <div>Horizon: {{ uavOSDData.data.obstacle_avoidance.horizon }}</div>
        <div>Upside: {{ uavOSDData.data.obstacle_avoidance.upside }}</div>
  
        <h2>Position State</h2>
        <div>GPS Number: {{ uavOSDData.data.position_state.gps_number }}</div>
        <div>Is Fixed: {{ uavOSDData.data.position_state.is_fixed }}</div>
        <div>Quality: {{ uavOSDData.data.position_state.quality }}</div>
        <div>RTK Number: {{ uavOSDData.data.position_state.rtk_number }}</div>
  
        <div>RC Lost Action: {{ uavOSDData.data.rc_lost_action }}</div>
        <div>RTH Altitude: {{ uavOSDData.data.rth_altitude }}</div>
  
        <h2>Storage</h2>
        <div>Total: {{ uavOSDData.data.storage.total }}</div>
        <div>Used: {{ uavOSDData.data.storage.used }}</div>
  
        <div>Total Flight Distance: {{ uavOSDData.data.total_flight_distance }}</div>
        <div>Total Flight Sorties: {{ uavOSDData.data.total_flight_sorties }}</div>
        <div>Total Flight Time: {{ uavOSDData.data.total_flight_time }}</div>
  
        <div>Track ID: {{ uavOSDData.data.track_id }}</div>
        <div>Vertical Speed: {{ uavOSDData.data.vertical_speed }}</div>
        <div>Wind Direction: {{ uavOSDData.data.wind_direction }}</div>
        <div>Wind Speed: {{ uavOSDData.data.wind_speed }}</div>
        <h2>Battery Information</h2>
          <div v-for="battery in uavOSDData.data.battery.batteries" :key="battery.sn">
            <div>SN: {{ battery.sn }}</div>
            <div>Capacity Percent: {{ battery.capacity_percent }}</div>
            <div>Temperature: {{ battery.temperature }}</div>
            <div>Voltage: {{ battery.voltage }}</div>
            <div>voltage:{{ battery.voltage }}</div>
          </div>
          <div>capacity_percent:{{uavOSDData.data.battery.capacity_percent}}</div>
          <div>landing_power:{{uavOSDData.data.battery.landing_power}}</div>
          <div>remain_flight_time:{{uavOSDData.data.battery.remain_flight_time}}</div>
          <div>return_home_power:{{uavOSDData.data.battery.return_home_power}}</div>
        <h2>Camera Information</h2>
          <div v-for="camera in uavOSDData.data.cameras" :key="camera.payload_index">
            <div>Payload Index: {{ camera.payload_index }}</div>
            <div>top: {{ camera.liveview_world_region.top }}</div>
            <div>bottom: {{ camera.liveview_world_region.bottom }}</div>
            <div>left: {{ camera.liveview_world_region.left }}</div>
            <div>right: {{ camera.liveview_world_region.right }}</div>
            <div>Record Time: {{ camera.record_time }}</div>
          <div>Recording State: {{ camera.recording_state }}</div>
          <div>Remaining Photo Number: {{ camera.remain_photo_num }}</div>
          <div>Remaining Record Duration: {{ camera.remain_record_duration }}</div>
          <div>Screen Split Enable: {{ camera.screen_split_enable }}</div>
          <div>Wide Exposure Mode: {{ camera.wide_exposure_mode }}</div>
          <div>Wide Exposure Value: {{ camera.wide_exposure_value }}</div>
          <div>Wide Focus Mode: {{ camera.wide_focus_mode }}</div>
          <div>Wide Focus State: {{ camera.wide_focus_state }}</div>
          <div>Wide Focus Value: {{ camera.wide_focus_value }}</div>
          <div>Wide ISO: {{ camera.wide_iso }}</div>
          <div>Wide Max Focus Value: {{ camera.wide_max_focus_value }}</div>
          <div>Wide Min Focus Value: {{ camera.wide_min_focus_value }}</div>
          <div>Wide Shutter Speed: {{ camera.wide_shutter_speed }}</div>
          <div>Zoom Exposure Mode: {{ camera.zoom_exposure_mode }}</div>
          <div>Zoom Exposure Value: {{ camera.zoom_exposure_value }}</div>
          <div>Zoom Factor: {{ camera.zoom_factor }}</div>
          <div>Zoom Focus Mode: {{ camera.zoom_focus_mode }}</div>
          <div>Zoom Focus State: {{ camera.zoom_focus_state }}</div>
          <div>Zoom Focus Value: {{ camera.zoom_focus_value }}</div>
          <div>Zoom ISO: {{ camera.zoom_iso }}</div>
          <div>Zoom Max Focus Value: {{ camera.zoom_max_focus_value }}</div>
          <div>Zoom Min Focus Value: {{ camera.zoom_min_focus_value }}</div>
          <div>Zoom Shutter Speed: {{ camera.zoom_shutter_speed }}</div>
          </div>
    </div>
  </template>
    <script setup>
    import { onMounted, ref, onUnmounted } from 'vue';
    import MQTT from 'mqtt';
    import { ElMessage } from 'element-plus';
    import { SN,ipConfig } from '@/types/ip_sn'    
    const uavOSDData = ref(null);
    
    // MQTT配置信息
    const pilotTopic = 'thing/product/' + SN.M3T_gateway + '/osd'; // 遥控器数据
    const uavTopic = 'thing/product/'+ SN.M3T_device + '/osd'; // 无人机数据
    //mqtt配置
    let options = {
      username: (import.meta.env.LOCAL_MQTT_USERNAME || ''),
      password: (import.meta.env.LOCAL_MQTT_PASSWORD || ''),//密码
      clientId: 'mqttx_6b413e4c',
      connectTimeout: 600000,
      keepalive: 10,//心跳，单位秒，如果后台开启监听可以快速知道有没有退出
      clean: true,
      reconnecrPeriod: 3000,//重连周期,1000毫秒，两次之间的时间间隔
      resubscribe: true,//如果连接断开并重新连接，则会再次自动订阅已订阅的主题（默认true）
    }
    //ws wss是在h5网页上websoket协议 而wx wxs是针对微信小程序使用 当然如果你用uniapp做app的话 使用的也是wx 
    const client = MQTT.connect(`ws://${ipConfig.ip}:8083/mqtt`, options);
    client.on('connect', (res) => {
      ElMessage.success("链接成功")
      client.subscribe(uavTopic, (err) => {
        if (!err) {
          ElMessage.success("订阅成功")
        }
      })
    }).on('message', (topic, message) => {
      let priData = JSON.parse(message)
      uavOSDData.value = priData
    }).on('reconnect', (topic, message) => {
      ElMessage.warning("重连")
    }).on('error', () => {
      console.log('error')
      //重新连接
      client.reconnect()
    })
     
    onMounted(async () => {
      try {
        // // 发布消息到MQTT主题
        // client.publish(mqttTopic, lineData, { qos: 1 }, (err) => {
        //   if (err) {
        //     console.error('MQTT消息发布失败:', err);
        //   } else {
        //     console.log('MQTT消息发布成功');
        //   }
        // });
      } catch (error) {
        console.error('MQTT初始化失败:', error);
      }
    });
     
    // MQTT消息接收回调
    client.on('message', (topic, message) => {
      console.log(`从主题${topic}接收到消息: ${message.toString()}`);
    });
     
    // 组件销毁时断开MQTT连接
    onUnmounted(() => {
      client.end();
    });
    </script>
     
    <style>
  .uav-osd-data{
    width: 800px;
    height: 500px;
  }
  div{
    margin: 10px;
    font-size: 20px;
    color: #333;
  }
    </style>