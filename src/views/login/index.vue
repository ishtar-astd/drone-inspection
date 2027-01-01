<template>
  <div class="login_container">
    <div class="login-theme"><ThemePicker /></div>
    <ApplyAccount v-model="registration" @applied="formState.username = $event; formState.password = ''" />
    <!-- three.js背景导入 -->
    <div id="login-three-container" ref="loginThreeContainer"></div>
    <!-- 无人机动画引入 -->
    <SurveyArt v-if="currentTheme.key !== 'classic'" />
    <div v-else class="uavContainer" aria-hidden="true">
      <droneAnimate></droneAnimate>
    </div>
    <!-- 技术栈词云动画导入 -->
    <div v-if="currentTheme.key === 'classic'" class="techStack" aria-hidden="true">
      <techStack></techStack>
    </div>
    <el-row class="loginPanel">
      <el-col class="login-col">
        <!-- 登陆表单 -->
        <el-form class="login_form" :model="formState" :rules="rules" @submit.prevent>
          <div class="login-brand">
            <img src="../../assets/images/ecut/logo.png" alt="北斗重点实验室" class="login-brand-logo">
          </div>
          <p class="login-title">无人机小区巡检系统</p>
          <p class="login-slogan">AERIAL INSPECTION</p>
            <a-form
              layout="inline"
              :model="formState"
              @finish="onSubmit"
              class="login-auth-form flex-row flex-justify-center flex-align-center"
            >
              <a-form-item>
                <a-input 
                v-model:value="formState.username" 
                placeholder="用户名" autocomplete="username">
                  <template #prefix
                    ><UserOutlined style="color: rgba(0, 0, 0, 0.25)"
                  /></template>
                </a-input>
              </a-form-item>
              <a-form-item>
                <a-input
                  v-model:value="formState.password"
                  type="password"
                  placeholder="密码" autocomplete="current-password">
                  <template #prefix
                    ><LockOutlined style="color: rgba(0, 0, 0, 0.25)"
                  /></template>
                </a-input>
              </a-form-item>
            </a-form>
          <!-- 友情连接 -->
          <el-form-item class="login-links">
            <el-link type="primary" href="https://chgcxy.ecut.edu.cn/main.htm" target="_blank">关于我们</el-link>
            <el-link type="primary" href="https://developer.dji.com/cn/cloud-api/" target="_blank">大疆官网</el-link>
          </el-form-item>
          <!-- 登录按钮 -->
          <p v-if="!serviceReady" class="login-status" role="status">
            {{ slowStart ? '登录服务尚未就绪，请检查 8004 后端。系统会继续重试。' : '正在连接登录服务，就绪后可登录…' }}
          </p>
          <div class="login-actions">
                <a-button
                  class="m0 login-btn"
                  type="primary"
                  html-type="button"
                  :loading="loading"
                  :disabled="loginBtnDisabled"
                  @click="onSubmit"
                >
                  登录
                </a-button>
                <a-button
                  class="m0 register-btn"
                  type="primary"
                  html-type="button"
                  :disabled="loading || !serviceReady"
                  @click="registration = true"
                >
                  注册
                </a-button>
          </div>
        </el-form>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
//收集账号和密码的数据
import SurveyArt from './SurveyArt.vue'
import { currentTheme } from '@/styles/theme'
import ApplyAccount from './ApplyAccount.vue'
import ThemePicker from '@/components/ThemePicker.vue'
import { computed, watch, onBeforeUnmount, onMounted, reactive, ref,UnwrapRef } from 'vue';

import { ElNotification } from 'element-plus';
//引入获取时间的函数
import { getTime } from '@/utils/time';
import droneAnimate from './component/droneAnimate.vue';// 无人机动画组件
import techStack from './component/technologyStack.vue';// 技术栈组件
// 大疆登录鉴权函数
import { login, LoginBody } from '@/api/manage'
import { ELocalStorageKey, EUserType } from '@/types'
import { LockOutlined, UserOutlined } from '@ant-design/icons-vue'
import { useRouter, useRoute } from 'vue-router';

//获取路由器
let $router = useRouter();
//路由对象
let $route = useRoute();
const registration = ref(false)
const loading = ref(false)
const loginThreeContainer = ref<HTMLDivElement>()
//定义数据库中存储的数据
const formState: UnwrapRef<LoginBody> = reactive({
  username: '',
  password: '',
  flag: EUserType.Web,
})

// Only the Vite development server exposes the local backend readiness probe.
const serviceReady = ref(!import.meta.env.DEV)
const slowStart = ref(false)
let retryTimer: number | undefined
let waitingSince = Date.now()
let disposed = false

async function checkService() {
  if (!import.meta.env.DEV) return true
  const controller = new AbortController()
  const timeout = window.setTimeout(() => controller.abort(), 4000)
  let ready = false
  try {
    const response = await fetch('/__login-ready', { cache: 'no-store', signal: controller.signal })
    ready = response.ok && (await response.json()).ready === true
  } catch {
    // Keep the entered values while Vite or the Java server starts.
  } finally {
    window.clearTimeout(timeout)
  }
  if (disposed) return false
  if (serviceReady.value) waitingSince = Date.now()
  serviceReady.value = ready
  slowStart.value = !ready && Date.now() - waitingSince >= 30000
  if (!ready) retryTimer = window.setTimeout(checkService, 2000)
  return ready
}

onMounted(checkService)
onBeforeUnmount(() => {
  disposed = true
  window.clearTimeout(retryTimer)
})

const loginBtnDisabled = computed(() =>
  !serviceReady.value || loading.value || !formState.username || !formState.password
)

async function onSubmit() {
  if (loginBtnDisabled.value) return
  loading.value = true
  try {
    if (!await checkService()) return
    const result = await login(formState)
    // The shared request interceptor already displays login errors.
    if (result.code !== 0) return
    localStorage.setItem(ELocalStorageKey.Token, result.data.access_token)
    localStorage.setItem(ELocalStorageKey.WorkspaceId, result.data.workspace_id)
    localStorage.setItem(ELocalStorageKey.Username, result.data.username)
    localStorage.setItem(ELocalStorageKey.UserId, result.data.user_id)
    localStorage.setItem(ELocalStorageKey.Flag, EUserType.Web.toString())
    let redirect: any = $route.query.redirect;
    $router.push({ path: redirect || '/home' });
    //登录成功的提示信息
    ElNotification({
      type: 'success',
      message: '欢迎回来',
      title: `HI,${getTime()}好`
    });
  } catch {
    // Check availability again, but never automatically re-submit credentials.
    if (!disposed) await checkService()
  } finally {
    loading.value = false
  }
}
//登陆表单需要效验规则
const rules = {
  //规则对象属性
  username: [
    { required: true, min: 5, max: 10, message: '账号长度至少5位', trigger: 'change' }
  ],
  password: [
    { required: true, min: 7, max: 15, message: '密码长度至少7位', trigger: 'change' }]
}

// three背景
import * as THREE from 'three';
import * as BufferGeometryUtils from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import cloud from "../../assets/images/洁白云朵图案.png";
// 实现云层效果方法
let camera: THREE.PerspectiveCamera,
    scene: THREE.Scene,
    renderer: THREE.WebGLRenderer,
    mesh: THREE.Mesh<THREE.BufferGeometry, THREE.ShaderMaterial>
let animationFrame: number
const StartTime = Date.now();
const BackGroundColor = '#997c9b'; // 背景色
const CloudCount = 8000; // 云数量
const perCloudZ = 2; // 每个云所占z轴的长度
const cameraPositionZ = CloudCount * perCloudZ;// 所有的云一共的Z轴长度
// X轴和Y轴平移的随机参数
const RandomPositionX = 500;
const RandomPositionY = 120;

onMounted(() => {
  startClouds()
  window.addEventListener('resize', resizeBackground)
});
function startClouds() {
  if (currentTheme.value.key !== 'classic') return
  if (!renderer) init()
  animate()
}
watch(() => currentTheme.value.key, () => {
  cancelAnimationFrame(animationFrame)
  startClouds()
})
function init() {
  // 创建相机
  camera = new THREE.PerspectiveCamera(30, window.innerWidth / window.innerHeight, 1, 1000);
  camera.position.x = Math.floor(RandomPositionX / 2);
  camera.position.z = cameraPositionZ;
  camera.position.y = Math.floor(RandomPositionY / 10);
  // 创建场景
  scene = new THREE.Scene();
  scene.background = new THREE.Color(BackGroundColor);
  // 在场景中添加雾的效果，Fog参数分别代表‘雾的颜色’、‘开始雾化的视线距离’、刚好雾化至看不见的视线距离’
  scene.fog = new THREE.Fog(0x000000, 0, 10000)
  const texture = new THREE.TextureLoader().load(cloud); // 加载文件
  let fog = new THREE.Fog(BackGroundColor, 1, 1000);
  const vs = `varying vec2 vUv;void main(){vUv = uv;gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 );}`;
  const fs = `
        uniform sampler2D map;
        uniform vec3 fogColor;
        uniform float fogNear;
        uniform float fogFar;
        varying vec2 vUv;
        void main()
        {
            float depth = gl_FragCoord.z / gl_FragCoord.w;
            float fogFactor = smoothstep( fogNear, fogFar, depth );
            gl_FragColor = texture2D( map, vUv );
            gl_FragColor.w *= pow( gl_FragCoord.z, 20.0 );
            gl_FragColor = mix( gl_FragColor, vec4( fogColor, gl_FragColor.w ), fogFactor );
        }
    `;
  //着色器材质 自定义材质
  const material = new THREE.ShaderMaterial({
    uniforms: {
      "map": {
        value: texture
      },
      "fogColor": {
        value: fog.color
      },
      "fogNear": {
        value: fog.near
      },
      "fogFar": {
        value: fog.far
      },
    },
    vertexShader: vs,
    fragmentShader: fs,
    transparent: true
  });
  // 创建平面图形
  const geometry = new THREE.PlaneGeometry(64, 64); // 64*64平面图形
  const geometries = []; // 一堆图形
  for (let i = 0; i < CloudCount; i++) {
    const plane = geometry.clone() // 克隆
    plane.translate(Math.random() * RandomPositionX, -Math.random() * RandomPositionY, i * perCloudZ)
    geometries.push(plane);
  }
  // 把一组图形合并一个
  const mergedGeometry = BufferGeometryUtils.mergeGeometries(geometries,false);
  // 生成网格
  mesh = new THREE.Mesh(mergedGeometry, material);
  // 加入场景中
  scene.add(mesh);

  renderer = new THREE.WebGLRenderer({
    antialias: false
  });
  renderer.setSize(window.innerWidth, window.innerHeight);

  loginThreeContainer.value?.appendChild(renderer.domElement);
}
function animate() {
  animationFrame = requestAnimationFrame(animate)
  camera.position.z = cameraPositionZ - (((Date.now() - StartTime) * 0.1) % cameraPositionZ);
  renderer.render(scene, camera)
}

// Stop rendering the login background before opening the map.
onBeforeUnmount(() => {
  cancelAnimationFrame(animationFrame)
  window.removeEventListener('resize', resizeBackground)
  mesh?.geometry.dispose()
  mesh?.material.uniforms.map.value.dispose()
  mesh?.material.dispose()
  renderer?.dispose()
})
function resizeBackground() {
  if (!renderer) return
  camera.aspect = window.innerWidth / window.innerHeight
  camera.updateProjectionMatrix()
  renderer.setSize(window.innerWidth, window.innerHeight)
}
</script>
<style scoped>
.login_container {
  position: relative;
  isolation: isolate;
  width: 100%;
  min-height: 100vh;
  min-height: 100dvh;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding: 48px clamp(40px, 7vw, 112px);
  color: var(--command-text);
  background: var(--command-background);
}

#login-three-container {
  position: absolute;
  inset: 0;
  z-index: -3;
  overflow: hidden;
}

#login-three-container :deep(canvas) {
  width: 100% !important;
  height: 100% !important;
  display: block;
  filter: saturate(0.72) brightness(0.7) contrast(1.04);
}

.login_container::before {
  content: '';
  position: absolute;
  inset: 0;
  z-index: -2;
  pointer-events: none;
  background:
    linear-gradient(90deg, color-mix(in srgb, var(--command-background) 88%, transparent) 0%, color-mix(in srgb, var(--command-background) 58%, transparent) 43%, color-mix(in srgb, var(--command-background) 30%, transparent) 66%, color-mix(in srgb, var(--command-background) 76%, transparent) 100%),
    linear-gradient(180deg, color-mix(in srgb, var(--command-background) 34%, transparent) 0%, color-mix(in srgb, var(--command-background) 8%, transparent) 42%, color-mix(in srgb, var(--command-background) 68%, transparent) 100%);
}

.login_container::after {
  content: '';
  position: absolute;
  inset: 0;
  z-index: -1;
  pointer-events: none;
  opacity: 0.24;
  background-image:
    linear-gradient(color-mix(in srgb, var(--command-accent) 14%, transparent) 1px, transparent 1px),
    linear-gradient(90deg, color-mix(in srgb, var(--command-accent) 14%, transparent) 1px, transparent 1px);
  background-size: 56px 56px;
  mask-image: radial-gradient(circle at 39% 48%, #000 0%, transparent 66%);
}

.uavContainer {
  position: absolute;
  top: 7%;
  left: 40%;
  z-index: 1;
  width: min(38vw, 560px);
  height: min(34vh, 300px);
  opacity: 0.76;
  overflow: hidden;
  pointer-events: none;
}

.uavContainer :deep(.drones-container) {
  width: 100%;
  height: 100%;
}

.uavContainer :deep(canvas) {
  display: block;
  width: 100% !important;
  height: 100% !important;
}

.techStack {
  position: absolute;
  left: 34%;
  top: 52%;
  z-index: 1;
  width: 58%;
  height: 72%;
  transform: translate(-50%, -50%);
  overflow: hidden;
  opacity: 0.52;
  pointer-events: none;
}

.loginPanel {
  position: relative;
  inset: auto;
  z-index: 4;
  flex: 0 0 auto;
  width: min(420px, 100%);
  max-width: 100%;
  height: auto;
  margin: 0 0 0 auto;
  padding: 0;
  overflow: visible;
  background: transparent;
}

.login-col {
  width: 100%;
}

.login_form {
  position: relative;
  width: 100%;
  padding: 34px 34px 30px;
  overflow: hidden;
  border: 1px solid color-mix(in srgb, var(--command-accent) 24%, transparent);
  border-radius: 8px;
  background:
    linear-gradient(145deg, color-mix(in srgb, var(--command-raised) 96%, transparent) 0%, color-mix(in srgb, var(--command-panel) 94%, transparent) 100%);
  box-shadow:
    0 28px 70px color-mix(in srgb, var(--command-background) 48%, transparent),
    inset 0 1px 0 rgba(255, 255, 255, 0.06);
  backdrop-filter: blur(18px);
}

.login_form::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 2px;
  background: linear-gradient(90deg, var(--command-accent-hover) 0%, var(--command-accent) 52%, color-mix(in srgb, var(--command-accent) 0%, transparent) 100%);
}

.login-brand {
  display: flex;
  align-items: center;
  min-height: 44px;
  padding-bottom: 20px;
  border-bottom: 1px solid color-mix(in srgb, var(--command-muted) 14%, transparent);
}

.login-brand-logo {
  height: 42px;
  max-width: 100%;
  object-fit: contain;
}

.login-title {
  margin: 22px 0 0;
  color: var(--command-text);
  font-size: 24px;
  font-weight: 650;
  line-height: 1.35;
}

.login-slogan {
  margin: 8px 0 26px;
  color: var(--command-muted);
  font-size: 11px;
  font-weight: 600;
  line-height: 1.4;
  letter-spacing: 0.14em;
}

.login-auth-form {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 12px;
  width: 100%;
}

.login-auth-form :deep(.ant-form-item) {
  width: 100%;
  margin: 0;
}

.login-auth-form :deep(.ant-input-affix-wrapper) {
  width: 100%;
  min-height: 44px;
  padding: 0 13px;
  border: 1px solid color-mix(in srgb, var(--command-muted) 28%, transparent);
  border-radius: 6px;
  background: color-mix(in srgb, var(--command-background) 70%, transparent);
  box-shadow: inset 0 1px 2px rgba(0, 0, 0, 0.16);
  transition: border-color 160ms ease, box-shadow 160ms ease, background 160ms ease;
}

.login-auth-form :deep(.ant-input-affix-wrapper:hover) {
  border-color: color-mix(in srgb, var(--command-accent) 50%, transparent);
  background: color-mix(in srgb, var(--command-header) 86%, transparent);
}

.login-auth-form :deep(.ant-input-affix-wrapper-focused) {
  border-color: var(--command-accent);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--command-accent) 16%, transparent);
}

.login-auth-form :deep(.ant-input) {
  color: var(--command-text);
  background: transparent;
}

.login-auth-form :deep(.ant-input::placeholder) {
  color: var(--command-muted);
}

.login-auth-form :deep(.ant-input-prefix) {
  margin-right: 9px;
  color: var(--command-muted);
}

.login-auth-form :deep(.anticon) {
  color: var(--command-muted) !important;
}

.login_form :deep(.el-form-item) {
  margin: 0;
}

.login-links {
  display: flex;
  margin: 14px 0 20px !important;
}

.login-links :deep(.el-form-item__content) {
  display: flex;
  align-items: center;
  width: 100%;
  gap: 22px;
}

.login-links :deep(.el-link) {
  margin: 0;
  color: var(--command-accent) !important;
  font-size: 13px;
  font-weight: 500;
}

.login-links :deep(.el-link:hover) {
  color: var(--command-accent-hover) !important;
}

.login-actions {
  display: flex;
  gap: 12px;
}

.login-status {
  margin: -6px 0 14px;
  color: var(--command-accent);
  font-size: 13px;
  line-height: 1.6;
}

.login-btn,
.register-btn {
  flex: 1 1 0;
  width: auto;
  min-width: 0;
  height: 42px;
  margin: 0 !important;
  border-radius: 6px;
  text-align: center;
  font-size: 14px;
  font-weight: 600;
  line-height: 40px;
  box-shadow: none;
  transition: background 160ms ease, border-color 160ms ease, color 160ms ease, transform 160ms ease;
}

.login-btn {
  border-color: var(--command-accent) !important;
  background: var(--command-accent) !important;
  color: var(--command-accent-ink) !important;
}

.login-btn:hover {
  border-color: var(--command-accent-hover) !important;
  background: var(--command-accent-hover) !important;
}

.register-btn {
  border-color: color-mix(in srgb, var(--command-accent) 34%, transparent) !important;
  background: color-mix(in srgb, var(--command-accent) 8%, transparent) !important;
  color: var(--command-accent) !important;
}

.register-btn:hover {
  border-color: color-mix(in srgb, var(--command-accent) 62%, transparent) !important;
  background: color-mix(in srgb, var(--command-accent) 16%, transparent) !important;
  color: var(--command-accent-hover) !important;
}

.login-btn:active,
.register-btn:active {
  transform: translateY(1px);
}

.login-btn:focus-visible,
.register-btn:focus-visible,
.login-links :deep(.el-link:focus-visible) {
  outline: 2px solid var(--command-accent-hover);
  outline-offset: 3px;
}

.login-btn:disabled,
.register-btn:disabled {
  border-color: color-mix(in srgb, var(--command-muted) 16%, transparent) !important;
  background: color-mix(in srgb, var(--command-muted) 16%, transparent) !important;
  color: color-mix(in srgb, var(--command-text) 48%, transparent) !important;
  cursor: not-allowed;
}

@media (max-width: 1024px) {
  .login_container {
    padding: 36px 42px;
  }

  .uavContainer {
    left: 34%;
    width: min(43vw, 500px);
  }

  .techStack {
    left: 30%;
    width: 62%;
    opacity: 0.4;
  }
}

@media (max-width: 720px) {
  .login_container {
    min-height: 100dvh;
    overflow-x: hidden;
    overflow-y: auto;
    display: block;
    padding: 24px 18px;
  }

  .login_container::before {
    background:
      linear-gradient(180deg, color-mix(in srgb, var(--command-background) 62%, transparent) 0%, color-mix(in srgb, var(--command-background) 26%, transparent) 34%, color-mix(in srgb, var(--command-background) 88%, transparent) 78%, color-mix(in srgb, var(--command-background) 96%, transparent) 100%);
  }

  .login_container::after {
    background-size: 44px 44px;
    mask-image: linear-gradient(180deg, #000 0%, transparent 72%);
  }

  .uavContainer {
    top: 4%;
    left: 48%;
    width: 78vw;
    height: 25vh;
    opacity: 0.52;
  }

  .techStack {
    top: 31%;
    left: 50%;
    width: 100%;
    height: 44%;
    opacity: 0.26;
  }

  .loginPanel {
    width: 100%;
    margin: min(37vh, 300px) auto 0;
  }

  .login_form {
    padding: 25px 22px 23px;
    background: color-mix(in srgb, var(--command-panel) 94%, transparent);
    box-shadow: 0 20px 48px color-mix(in srgb, var(--command-background) 40%, transparent);
  }

  .login-brand {
    padding-bottom: 16px;
  }

  .login-brand-logo {
    height: 36px;
  }

  .login-title {
    margin-top: 17px;
    font-size: 20px;
  }

  .login-slogan {
    margin: 6px 0 20px;
    font-size: 10px;
  }

  .login-links {
    margin: 12px 0 17px !important;
  }
}

@media (max-height: 720px) and (min-width: 721px) {
  .login_container {
    padding-top: 24px;
    padding-bottom: 24px;
  }

  .login_form {
    padding-top: 24px;
    padding-bottom: 22px;
  }

  .login-title {
    margin-top: 15px;
  }

  .login-slogan {
    margin-bottom: 18px;
  }
}
</style>
