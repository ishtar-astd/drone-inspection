import { reactive } from "vue";

export const gatewayWsOSD = reactive({
    biz_code: "device_osd",
    version: "1.0",
    timestamp: 146052438362,
    data: {
      host: {
        latitude: 113.44444,
        longitude: 23.45656,
        height: 44.35,
        attitude_head: 90,
        elevation: 40,
        horizontal_speed: 0,
        vertical_speed: 2.3
      },
      "sn": "string"
    }
  });
export const deviceWsOSD = reactive({
    biz_code: "device_osd",
    version: "1.0",
    timestamp: Date.now(), // 使用当前时间戳
    data: {
        host: {
        attitude_head: 96.5,
        attitude_pitch: 0.3,
        attitude_roll: -1.5,
        battery: {
            batteries: [], 
            capacity_percent: 86,
            landing_power: 5,
            remain_flight_time: 0,
            return_home_power: 0
        },
        distance_limit_status: {
            state: 0,
            distance_limit: 5000
        },
        elevation: 0,
        firmware_version: "10.01.0805",
        gear: 1,
        height: -43.165478,
        height_limit: 120,
        home_distance: 0,
        horizontal_speed: 0,
        latitude: 0, 
        longitude: 0, 
        mode_code: 0,
        payload: [],
        position_state: {
            gps_number: 0,
            is_fixed: 0,
            quality: 0,
            rtk_number: 0
        },
        storage: {
            total: 0,
            used: 0
        },
        total_flight_distance: 0,
        total_flight_time: 0,
        track_id: "",
        vertical_speed: 0,
        wind_direction: 0,
        wind_speed: 0
        },
        sn: (import.meta.env.VITE_SN_M350RTK_DEVICE || '')
}
});

export const dockWsOSD = reactive({
  tid: "e678d73b-2cb6-490e-927c-d6aebaf1e8e3",
  bid: "158bad17-d154-472d-a50a-937598add6d1",
  timestamp: 1742046581930,
  data: {
      job_number: 0,
      acc_time: 162352,
      activation_time: 1736729794,
      maintain_status: {
          maintain_status_array: [
              {
                  state: 0,
                  last_maintain_type: 17,
                  last_maintain_time: 0,
                  last_maintain_work_sorties: 0
              },
              {
                  state: 0,
                  last_maintain_type: 18,
                  last_maintain_time: 0,
                  last_maintain_work_sorties: 0
              }
          ]
      },
      electric_supply_voltage: 32767,
      working_voltage: 27742,
      working_current: 0,
      backup_battery: {
          voltage: 13317,
          temperature: 20.7,
          switch: 1
      },
      drone_battery_maintenance_info: {
          maintenance_state: 0,
          maintenance_time_left: 0,
          heat_state: 0,
          batteries: [
              {
                  index: 0,
                  capacity_percent: 45,
                  voltage: 14765,
                  temperature: 21.7
              }
          ]
      }
  },
  gateway: (import.meta.env.VITE_SN_DOCK2_GATEWAY || '')
})
