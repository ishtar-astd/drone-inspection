<template>
  <!-- 外层容器包裹，增加科技感背景和边框 -->
  <div class="breadcrumb-container">
    <!-- 顶部左侧静态图标 -->
    <el-icon v-if="showFold" class="fold-toggle-icon" @click="changeIcon">
      <component :is="LayOutSettingStore.fold ? 'Fold' : 'Expand'"></component>
    </el-icon>
    <!-- 左侧面包屑 增加科技感装饰 -->
    <el-breadcrumb class="tech-breadcrumb" separator-icon="ArrowRight">
      <!-- 面包动态展示路由名字与标题 -->
      <el-breadcrumb-item v-for="(item, index) in $route.matched" :key="index" v-show="item.meta.title" :to="item.path"
        class="breadcrumb-item">
        <!-- 图标容器 -->
        <div class="icon-wrapper">
          <el-icon class="route-icon">
            <component :is="item.meta.icon"></component>
          </el-icon>
        </div>
        <!-- 面包屑展示匹配路由的标题 -->
        <span class="route-title">{{ item.meta.title }}</span>
      </el-breadcrumb-item>
    </el-breadcrumb>

    <!-- 真实天气模块（科技感风格） -->
    <div class="weather-container">
      <!-- 加载中占位 -->
      <template v-if="isLoading">
        <el-icon class="weather-icon">
          <Loading />
        </el-icon>
        <span class="weather-text">加载中...</span>
      </template>
      <!-- 天气内容 -->
      <template v-else>
        <!-- 使用 Iconify 图标 -->
        <i class="weather-icon iconify" :data-icon="weatherIconName" data-inline="false"></i>
        <span class="weather-text">{{ weatherTemp }} {{ weatherStatus }}</span>
        <span class="weather-city">({{ city }})</span>
      </template>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onBeforeUnmount } from 'vue';
import useLayOutSettingStore from '@/store/modules/setting';

withDefaults(defineProps<{ showFold?: boolean }>(), { showFold: true });
const weatherIconName = ref('twemoji:sun-with-face'); // 默认图标
// 获取layout配置仓库
const LayOutSettingStore = useLayOutSettingStore();

// 天气相关状态（真实数据）
const isLoading = ref(true);          // 加载状态
const city = ref('南昌市');           // 城市（默认北京，可动态定位）
const weatherTemp = ref('');          // 温度
const weatherStatus = ref('');        // 天气状态
const weatherIcon = ref('Loading');   // 天气图标

// 高德天气API配置
const AMAP_API_KEY = (import.meta.env.VITE_AMAP_KEY_2 || '');
// 城市编码（可通过定位接口获取）
const CITY_CODE = '360100';

// 更新映射表：中文天气 → Iconify 图标名
const weatherIconMap: Record<string, string> = {
  '晴': 'twemoji:sun-with-face',
  '多云': 'twemoji:partly-sunny',
  '阴': 'twemoji:cloud',
  '小雨': 'twemoji:cloud-with-rain',
  '中雨': 'twemoji:cloud-with-rain',
  '大雨': 'twemoji:cloud-with-heavy-rain',
  '暴雨': 'twemoji:cloud-with-lightning-and-rain',
  '大暴雨': 'twemoji:cloud-with-lightning-and-rain',
  '特大暴雨': 'twemoji:cloud-with-lightning-and-rain',
  '小雪': 'twemoji:snowflake',
  '中雪': 'twemoji:snowflake',
  '大雪': 'twemoji:snowflake',
  '暴雪': 'twemoji:snowflake',
  '雷阵雨': 'twemoji:cloud-with-lightning',
  '强雷阵雨': 'twemoji:cloud-with-lightning',
  '雷阵雨伴有冰雹': 'twemoji:cloud-with-lightning-and-rain',
  '毛毛雨/细雨': 'twemoji:cloud-with-light-rain',
  '雾': 'twemoji:fog',
  '浓雾': 'twemoji:fog',
  '强浓雾': 'twemoji:fog',
  '轻雾': 'twemoji:fog',
  '大风': 'twemoji:wind-blown-snow',
  '沙尘': 'twemoji:wind-blown-snow',
  '扬沙': 'twemoji:wind-blown-snow',
  '浮尘': 'twemoji:wind-blown-snow',
  '霾': 'twemoji:smog',
  '日出': 'twemoji:rising-sun',
  '日落': 'twemoji:setting-sun',
  '夜间': 'twemoji:crescent-moon',
  '闪电': 'twemoji:zap'
};

// 获取真实天气数据
const getRealWeather = async () => {
  try {
    isLoading.value = true;
    // 高德天气API接口（实时天气）
    const url = `https://restapi.amap.com/v3/weather/weatherInfo?key=${AMAP_API_KEY}&city=${CITY_CODE}&extensions=base&output=json`;
    const res = await fetch(url);
    const data = await res.json();

    // 在解析天气数据后
    if (data.status === '1' && data.lives && data.lives.length > 0) {
      const weatherData = data.lives[0];
      city.value = weatherData.city;
      weatherTemp.value = `${weatherData.temperature}℃`;
      weatherStatus.value = weatherData.weather;

      // 匹配 Iconify 图标（无匹配则用晴天）
      weatherIconName.value = weatherIconMap[weatherData.weather] || 'twemoji:sun-with-face';
    } else {
      // 默认值
      weatherTemp.value = '25℃';
      weatherStatus.value = '晴';
      weatherIconName.value = 'twemoji:sun-with-face';
    }
  } catch (err) {
    // 网络错误/接口失败，用默认值
    console.error('获取天气失败：', err);
    weatherTemp.value = '25℃';
    weatherStatus.value = '晴';
    weatherIcon.value = 'Sunny';
  } finally {
    isLoading.value = false;
  }
};

// 点击折叠/展开图标方法
const changeIcon = () => {
  LayOutSettingStore.fold = !LayOutSettingStore.fold;
};

// 组件挂载时获取天气（每隔10分钟刷新一次）
let weatherTimer: ReturnType<typeof setInterval> | undefined;
onMounted(() => {
  getRealWeather();
  weatherTimer = setInterval(getRealWeather, 10 * 60 * 1000);
});
onBeforeUnmount(() => clearInterval(weatherTimer));

</script>

<script lang="ts">
export default {
  name: 'Breadcrumb',
  
}
</script>

<style scoped>
/* 外层容器 - 科技感背景和边框 */
.breadcrumb-container {
  display: flex;
  align-items: center;
  padding: 8px 16px;
  background: linear-gradient(135deg, var(--command-background) 0%, var(--command-panel) 100%);
  border: 1px solid color-mix(in srgb, var(--command-accent) 30%, transparent);
  border-radius: 0 8px;
  box-shadow: 0 0 15px color-mix(in srgb, var(--command-accent) 10%, transparent),
    inset 0 0 10px color-mix(in srgb, var(--command-accent) 5%, transparent);
  position: relative;
  overflow: hidden;
  width: 80vw;
  margin-left: 0px;
  justify-content: space-between;
}

/* 伪元素 - 动态流光效果 */
.breadcrumb-container::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 50%;
  height: 100%;
  background: linear-gradient(90deg,
      transparent,
      color-mix(in srgb, var(--command-accent) 20%, transparent),
      transparent);
  animation: lightFlow 3s linear infinite;
}

/* 折叠/展开图标样式 */
.fold-toggle-icon {
  margin-right: 12px;
  color: var(--command-accent);
  font-size: 30px;
  cursor: pointer;
  transition: all 0.3s ease;
  padding: 4px;
  border-radius: 4px;
  border: 1px solid transparent;
}

.fold-toggle-icon:hover {
  color: var(--command-accent-hover);
  border-color: color-mix(in srgb, var(--command-accent) 50%, transparent);
  box-shadow: 0 0 8px color-mix(in srgb, var(--command-accent) 40%, transparent);
  transform: scale(1.05);
}

/* 面包屑整体样式 */
.tech-breadcrumb {
  flex: 1;
  margin-right: 20px;
}

/* 面包屑每一项样式 */
.breadcrumb-item {
  display: flex;
  align-items: center;
  color: var(--command-muted) !important;
  position: relative;
  padding: 4px 8px;
  border-radius: 4px;
  transition: all 0.3s ease;
}

/* 面包屑项 hover 效果 */
.breadcrumb-item:hover {
  background: color-mix(in srgb, var(--command-accent) 10%, transparent);
  box-shadow: 0 0 8px color-mix(in srgb, var(--command-accent) 20%, transparent);
  transform: translateX(2px);
}

/* 图标容器 - 科技感装饰 */
.icon-wrapper {
  margin-right: 6px;
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: color-mix(in srgb, var(--command-accent) 10%, transparent);
  border-radius: 4px;
  border: 1px solid color-mix(in srgb, var(--command-accent) 20%, transparent);
}

/* 路由图标样式 */
.route-icon {
  color: var(--command-accent) !important;
  font-size: 16px;
}

/* 路由标题样式 */
.route-title {
  color: var(--command-text) !important;
  font-size: 14px;
  position: relative;
  padding: 0 2px;
}

/* 标题下划线 - 科技感线条 */
.route-title::after {
  content: '';
  position: absolute;
  bottom: -2px;
  left: 0;
  width: 0;
  height: 1px;
  background: linear-gradient(90deg, var(--command-accent), var(--command-accent-hover));
  transition: width 0.3s ease;
}

.breadcrumb-item:hover .route-title::after {
  width: 100%;
}

/* 分隔符样式修改 - 科技感箭头 */
:deep(.el-breadcrumb__separator) {
  color: color-mix(in srgb, var(--command-accent) 50%, transparent) !important;
  margin: 0 8px;
  font-size: 14px;
  transition: all 0.3s ease;
}

.breadcrumb-item:hover+ :deep(.el-breadcrumb__separator) {
  color: var(--command-accent) !important;
  transform: scale(1.1);
}

/* 真实天气模块样式 */
.weather-container {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 12px;
  border-radius: 4px;
  border: 1px solid color-mix(in srgb, var(--command-accent) 30%, transparent);
  background: color-mix(in srgb, var(--command-header) 80%, transparent);
  cursor: default;
  transition: all 0.3s ease;
  transform: translateZ(0);
}

/* 天气模块悬浮效果 */
.weather-container:hover {
  border-color: color-mix(in srgb, var(--command-accent) 50%, transparent);
  box-shadow: 0 0 8px color-mix(in srgb, var(--command-accent) 40%, transparent);
  transform: scale(1.05);
}

/* 天气图标样式 */
.weather-icon {
  color: var(--command-accent) !important;
  font-size: 18px !important;
  filter: drop-shadow(0 0 2px color-mix(in srgb, var(--command-accent) 80%, transparent));
  transition: all 0.3s ease;
}

/* 天气文字样式 */
.weather-text {
  color: var(--command-muted) !important;
  font-size: 14px;
  transition: all 0.3s ease;
}
/* Iconify 图标样式 */
.weather-icon.iconify {
  color: var(--command-accent) !important;
  font-size: 18px !important;
  width: 18px;
  height: 18px;
  display: inline-block;
  vertical-align: middle;
  filter: drop-shadow(0 0 2px color-mix(in srgb, var(--command-accent) 80%, transparent));
  transition: all 0.3s ease;
}
/* 城市名样式 */
.weather-city {
  color: color-mix(in srgb, var(--command-accent) 70%, transparent) !important;
  font-size: 12px;
}

/* 悬浮时文字变色 */
.weather-container:hover .weather-text,
.weather-container:hover .weather-city {
  color: var(--command-accent-hover) !important;
  text-shadow: 0 0 3px color-mix(in srgb, var(--command-accent) 50%, transparent);
}

/* 流光动画 */
@keyframes lightFlow {
  0% {
    left: -100%;
  }

  100% {
    left: 100%;
  }
}

/* 适配深色模式 */
@media (prefers-color-scheme: dark) {
  .breadcrumb-container {
    background: linear-gradient(135deg, var(--command-background) 0%, var(--command-header) 100%);
  }
}
</style>
