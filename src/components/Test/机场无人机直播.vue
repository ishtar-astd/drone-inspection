<template>
  <div class="flex-column flex-justify-start flex-align-center">
    <div style="width: 500px;height:350px" ref="videoDock" class="video-container"></div>
    <div style="width: 500px;height:350px" ref="videoDevice" class="video-container"></div>
    <div class="flex-row flex-justify-center flex-align-center mt10">
      <template v-if="liveState && isDockLive">
        <span class="mr10">Lens:</span>
        <a-radio-group v-model:value="selectedLens" button-style="solid">
          <!-- <a-radio-group v-model:value="lensSelected" button-style="solid"></a-radio-group> -->
          <!-- <a-radio-button v-for="lens in lensList" :key="lens" :value="lens">{{ lens }}</a-radio-button> -->
          <!-- 遍历4个镜头类型生成按钮 -->
          <a-radio-button v-for="(text, key) in lensTypes" :key="key" :value="key">
            {{ text }}
          </a-radio-button>
          <!-- 切换按钮：点击发送MQTT指令 -->
          <a-button @click="sendLensChange">切换镜头</a-button>
        </a-radio-group>
      </template>
      <template v-else>
        <a-select class="ml10" style="width:150px" placeholder="Select Drone" v-model:value="droneSelected">
          <a-select-option v-for="item in droneList" :key="item.value" :value="item.value" @click="onDroneSelect(item)">
            {{ item.label }}
          </a-select-option>
        </a-select>
        <a-select class="ml10" style="width:150px" placeholder="Select Camera" v-model:value="cameraSelected">
          <a-select-option v-for="item in cameraList" :key="item.value" :value="item.value"
            @click="onCameraSelect(item)">
            {{ item.label }}
          </a-select-option>
        </a-select>
      </template>
    </div>
    <div class="mt10 flex-row flex-justify-center flex-align-center">
      <a-button v-if="liveState && isDockLive" type="primary" large @click="onSwitch">Switch Lens</a-button>
      <a-button v-else type="primary" large @click="onStart">Play</a-button>
      <a-button class="ml20" type="primary" large @click="onStop">Stop</a-button>
    </div>
  </div>
</template>

<script lang="ts" setup>
import { message } from 'ant-design-vue';
import { onMounted, ref } from 'vue';
import { CURRENT_CONFIG as config } from '@/api/http/config';
import { changeLivestreamLens, getLiveCapacity, setLivestreamQuality, startLivestream, stopLivestream } from '@/api/manage';
import flvjs from 'flv.js';
import { ipConfig, SN } from '@/types/ip_sn';
import { uuidv4 } from '@/utils/uuid';
import MQTT from 'mqtt';
import { ElMessage } from 'element-plus';

const videoDock = ref(null);
// 全局变量：存储播放器实例和视频元素
let flvPlayer = null;
let videoElement = null;
// 播放器容器（和模板中的 ref 对应）
const videoDevice = ref(null);
const videoList = ref()
const droneList = ref();
const cameraList = ref();
const droneSelected = ref();
const cameraSelected = ref();
const videoSelected = ref();
const videoId = ref();
const liveState = ref(false);
const lensList = ref([]);
const lensSelected = ref();
const isDockLive = ref(false);
const nonSwitchable = 'normal';
// 定义镜头类型：key是要传给MQTT的字段值，value是按钮显示文本
const lensTypes = {
  ir: "红外",
  wide: "广角",
  zoom: "变焦"
};
// 响应式变量存储选中的镜头值
const selectedLens = ref("normal"); // 默认选中“默认”
interface SelectOption {
  value: any,
  label: string,
  more?: any
}

// MQTT 配置
const MQTT_OPTIONS = {
  "username": (import.meta.env.LOCAL_MQTT_USERNAME || ''),
  "password": (import.meta.env.LOCAL_MQTT_PASSWORD || ''),
  "clientId": `mqtt_${uuidv4().slice(0, 8)}`,
  "connectTimeout": 600000,
  "keepalive": 30,
  "clean": true,
  "reconnectPeriod": 3000,
  "resubscribe": true,
};

// 核心变量
const bid = ref(uuidv4());
const flight_id = ref(uuidv4());
let baseTid = uuidv4();
let timestamp = Date.now();
const GATEWAY_SN = SN.DOCK2_gateway;
const client = MQTT.connect(
  `ws://${ipConfig.ip}:8083/mqtt`,
  MQTT_OPTIONS
);


// 新增：发送切换镜头的 MQTT 消息
const sendLensChange = () => {
  console.log('切换镜头');
  // 确保 selectedLens.value 是字符串类型
  selectedLens.value = selectedLens.value.toString();
  timestamp = Date.now();
  // 构造切换镜头的 payload（模仿现有 MQTT 发送格式，移除 bid 按需求，保持字段为字符串）
  const payload = {
    // 若不需要 bid 则删除该行，根据你的需求调整
    // "bid": bid.value,
    "tid": `${baseTid}_lens_change_${timestamp}`,
    "timestamp": timestamp.toString(), // 转为字符串，符合要求
    "method": "live_lens_change",
    "data": {
      "video_type": selectedLens.value // 选中的镜头类型
    }
  };

  client.publish(
    `thing/product/${GATEWAY_SN}/services`,
    JSON.stringify(payload),
    { "qos": 1 },
    (err) => {
      if (err) {
        console.error("[切换镜头失败]", err);
        ElMessage.error('切换镜头失败');
      } else {
        ElMessage.info(`正在切换为${lensTypes[selectedLens.value]}镜头`);
        playDeviceVideo();
      }
    }
  );
};


client.on('message', (topic, message) => {
  const msg = JSON.parse(message.toString());
  console.log('[收到消息]', topic, msg);

  // 7. 镜头响应
if (topic.endsWith('services_reply') && msg["method"] === 'live_lens_change') {
  console.log('收到镜头响应', msg);
  if (msg["data"]?.["result"] === 0) {
    console.log("[切换镜头成功]");
    ElMessage.success(`切换为${lensTypes[selectedLens.value]}镜头成功`);
  } else {
    console.error("[切换镜头失败]", msg["data"]?.["error_code"]);
    ElMessage.error(`切换${lensTypes[selectedLens.value]}镜头失败`);
  }
}

});

const onRefresh = async () => {
  console.log('你好')
  droneList.value = [];
  cameraList.value = [];
  videoSelected.value = null;
  await getLiveCapacity({})
    .then((res) => {
      if (res.code === 0 && res.data) {
        const temp = res.data.map((ele: any) => ({
          label: `${ele.name}-${ele.sn}`,
          value: ele.sn,
          more: ele.cameras_list,
        }));
        droneList.value = temp;
      }
    })
    .catch((error) => {
      message.error(error);
    });
};

const onStart = async () => {
  if (!droneSelected.value || !cameraSelected.value) {
    message.warn('Please select a drone and camera.');
    return;
  }
  videoId.value = `${droneSelected.value}/${cameraSelected.value}/${videoSelected.value || nonSwitchable}-0`;
  const liveURL = config.rtmpURL;
  await startLivestream({
    url: liveURL,
    video_id: videoId.value,
    url_type: 1,
    video_quality: 0,
  })
    .then((res) => {
      if (res.code === 0) {
      }
    })
    .catch((err) => {
      console.error(err);
    });
  liveState.value = true;
};

const playDockVideo = () => {
  if (flvjs.isSupported()) {
    const videoElement = document.createElement('video');
    videoElement.controls = true;
    videoDock.value.appendChild(videoElement);
    const flvPlayer = flvjs.createPlayer({
      type: 'flv',
      url: `http://${ipConfig.ip}:8080/live/+var(n,x)+-165-0-7.flv`,
      isLive: true,
    }, {
      enableStashBuffer: false,
    });
    flvPlayer.attachMediaElement(videoElement);
    flvPlayer.load();
    flvPlayer.play();
  }
};

const playDeviceVideo = () => {
  // ------------- 关键：先清理旧的播放器和视频元素 -------------
  if (flvPlayer) {
    flvPlayer.destroy(); // 销毁播放器实例，释放资源
    console.log('销毁播放器实例，释放资源');
    flvPlayer = null; // 置为 null
  }
  if (videoElement && videoDevice.value) {
    videoDevice.value.removeChild(videoElement); // 移除旧视频元素
    console.log('移除旧视频元素');
    videoElement = null; // 置为 null
  }
  if (flvjs.isSupported()) {
    videoElement = document.createElement('video');
    videoElement.controls = true;
    videoDevice.value.appendChild(videoElement);
    const flvPlayer = flvjs.createPlayer({
      type: 'flv',
      url: `http://${ipConfig.ip}:8080/live/+var(n,x)+-81-0-0.flv`,
      // url: `http://${ipConfig.ip}:1935/live/1.flv`,
      isLive: true,
    }, {
      enableStashBuffer: false,
    });
    flvPlayer.attachMediaElement(videoElement);
    flvPlayer.load();
    flvPlayer.play();
  }
};
const onStop = () => {
  videoId.value = `${droneSelected.value}/${cameraSelected.value}/${videoSelected.value || nonSwitchable}-0`;

  stopLivestream({
    video_id: videoId.value,
  }).then((res) => {
    if (res.code === 0) {
      message.success(res.message);
      liveState.value = false;
    }
  });
};

const onDroneSelect = (val: any) => {
  droneSelected.value = val.value;
  cameraList.value = val.more.map((ele: any) => ({
    label: ele.name,
    value: ele.index,
    more: ele.videos_list,
  }));
};
const onSwitch = () => {
  if (lensSelected.value === undefined || lensSelected.value === nonSwitchable) {
    message.info('The ' + nonSwitchable + ' lens cannot be switched, please select the lens to be switched.', 8)
    return
  }
  changeLivestreamLens({
    video_id: videoId.value,
    video_type: lensSelected.value
  }).then(res => {
    if (res.code === 0) {
      message.success('Switching live camera successfully.')
    }
  })
}
const onCameraSelect = (val: SelectOption) => {
  cameraSelected.value = val.value
  const result: Array<SelectOption> = []
  videoSelected.value = undefined
  videoList.value = []
  lensList.value = []
  if (!val.more) {
    return
  }

  val.more.forEach((ele: any) => {
    result.push({ label: ele.type, value: ele.index, more: ele.switch_video_types })
  })
  videoList.value = result
  if (videoList.value.length === 0) {
    return
  }
  const firstVideo: SelectOption = videoList.value[0]
  videoSelected.value = firstVideo.value
  lensList.value = firstVideo.more
  lensSelected.value = firstVideo.label
  isDockLive.value = lensList.value?.length > 0
}
onMounted(() => {
  onRefresh();
  playDockVideo()
  playDeviceVideo()
})
</script>

<style lang="scss" scoped>
@import '@/styles/stylesDJI/index.scss';

.video-container {
  overflow-y: auto;
  text-align: left;
  width: 100%;
  height: 100%;
  border-radius: 8px;
  cursor: move;
  z-index: 6;
  margin: 0px;
}
</style>