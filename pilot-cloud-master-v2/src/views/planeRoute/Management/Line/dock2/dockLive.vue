<template>
  <div class="flex-column flex-justify-start flex-align-center">
    <!-- <div style="width: 500px;height:350px" ref="videoDock" class="video-container"></div>
    <div style="width: 500px;height:350px" ref="videoDevice" class="video-container"></div> -->
    <div class=" ">
      <template v-if="liveState && isDockLive">
        <span class="mr10">Lens:</span>
        <a-radio-group v-model:value="lensSelected" button-style="solid">
          <a-radio-button v-for="lens in lensList" :key="lens" :value="lens">{{ lens }}</a-radio-button>
        </a-radio-group>
      </template>
      <template v-else>
        <!-- <a-select class="ml10" style="width:232px" placeholder="Select Drone" v-model:value="droneSelected"> -->
        <a-select style="width:187px;margin-bottom: 3px;" placeholder="Select Drone" v-model:value="droneSelected">
          <a-select-option v-for="item in droneList" :key="item.value" :value="item.value" @click="onDroneSelect(item)">
            {{ item.label }}
          </a-select-option>
        </a-select>

        <!-- <a-select class="ml10" style="width:232px" placeholder="Select Camera" v-model:value="cameraSelected"> -->
        <a-select  style="width:187px;margin-bottom: 3px;" placeholder="Select Camera" v-model:value="cameraSelected">
          <a-select-option v-for="item in cameraList" :key="item.value" :value="item.value"
            @click="onCameraSelect(item)">
            {{ item.label }}
          </a-select-option>
        </a-select>
          <el-button  type="primary" large @click="onStart">开始直播</el-button>
          <el-button  type="primary" large @click="onStop">停止直播</el-button>
      </template>
    </div>
    <div>
      <el-button v-if="liveState && isDockLive" type="primary"  @click="onSwitch" style="margin-top: 10px;">切换镜头</el-button>
      <el-button  v-if="liveState && isDockLive" type="primary" large @click="onStop" style="margin-top: 10px;">停止直播</el-button>
    </div>
    
      <!-- <a-button v-if="liveState && isDockLive" type="primary" large @click="onSwitch">Switch Lens</a-button> -->
      <!-- <a-button v-else type="primary" large @click="onStart">Play</a-button> -->
      <!--<a-button class="ml20" type="primary" large @click="onStop">Stop</a-button> -->

  </div>
</template>

<script lang="ts" setup>
import { message } from 'ant-design-vue';
import { onMounted, ref} from 'vue';
import axios from 'axios';
import { ElMessage } from 'element-plus';
import { CURRENT_CONFIG as config } from '@/api/http/config';
import { changeLivestreamLens, getLiveCapacity, setLivestreamQuality, startLivestream, stopLivestream } from '@/api/manage';
import flvjs from 'flv.js';
import { ipConfig } from '@/types/ip_sn';

const videoDock = ref(null);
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
interface SelectOption {
  value: any,
  label: string,
  more?: any
}
const onRefresh = async () => {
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
  // 传递py后端参数
  axios.get(`http://${ipConfig.ip}:8004/open_status/`, {

  })
  .then(response => {
    console.log('后端响应:', response.data)
    ElMessage.success('开始识别视频。。。')
  })
  .catch(error => {
    console.error('上传失败:', error.response?.data || error.message)
    ElMessage.error('状态上传失败')
  })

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

// const playDockVideo = () => {
//   if (flvjs.isSupported()) {
//     const videoElement = document.createElement('video');
//     videoElement.controls = true;
//     videoDock.value.appendChild(videoElement);
//     const flvPlayer = flvjs.createPlayer({
//       type: 'flv',
//       url: `http://${ipConfig.ip}:8080/live/+var(n,x)+-165-0-7.flv`,
//       isLive: true,
//     }, {
//       enableStashBuffer: false,
//     });
//     flvPlayer.attachMediaElement(videoElement);
//     flvPlayer.load();
//     flvPlayer.play();
//   }
// };

// const playDeviceVideo = () => {
//   if (flvjs.isSupported()) {
//     const videoElement = document.createElement('video');
//     videoElement.controls = true;
//     videoDevice.value.appendChild(videoElement);
//     const flvPlayer = flvjs.createPlayer({
//       type: 'flv',
//       url: `http://${ipConfig.ip}:8080/live/+var(n,x)+-81-0-0.flv`,
//       // url: `http://${ipConfig.ip}:1935/live/1.flv`,
//       isLive: true,
//     }, {
//       enableStashBuffer: false,
//     });
//     flvPlayer.attachMediaElement(videoElement);
//     flvPlayer.load();
//     flvPlayer.play();
//   }
// };
const onStop = () => {
  // 传递py后端参数
  axios.get(`http://${ipConfig.ip}:8004/close_status/`, {

  })
  .then(response => {
    console.log('后端响应:', response.data)
    ElMessage.success('关闭识别。。。')
  })
  .catch(error => {
    console.error('上传失败:', error.response?.data || error.message)
    ElMessage.error('状态上传失败')
  })

  // 结束拉流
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
  // playDockVideo()
  // playDeviceVideo()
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