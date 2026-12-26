<template>
  <div id="container" ref="container"></div>
</template>
 
<script setup>
import * as THREE from 'three';
import { onMounted, onUnmounted, ref } from 'vue';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls';
import { CSS3DRenderer, CSS3DObject } from 'three/examples/jsm/renderers/CSS3DRenderer';
import { useRafFn } from '@vueuse/core';
 
const container = ref(null);
let camera, scene, renderer, controls, staticLabel;
 
const words = [
  'MQTT', 'HTTPS','java','shp.js','上云api', 'minIO', 'Vue', 'Node.js',  'webGL', 'WebSocket', 'axios', 'SQL', 'Three.js', 'echarts', 'javaScript', 'Cesium', 'webRTC', 'yoloV8','openCV','pytorch',
 
];
const wordColors = ['var(--command-accent)', 'var(--command-accent-hover)', 'var(--command-map-finding)', 'var(--command-muted)', '#d8c0df'];
 
onMounted(() => {
  init();
  createOrbitControls();
  createWords();
  createStaticLabel();  
  useRafFn(render);
});
 
function init() {
  const aspect = window.innerWidth / window.innerHeight;
  camera = new THREE.PerspectiveCamera(75, aspect, 1, 5000);
  camera.position.set(0, 0, 1000);
 
  scene = new THREE.Scene();
  scene.background = null;
  renderer = new CSS3DRenderer();
  renderer.setSize(window.innerWidth, window.innerHeight);
  container.value.appendChild(renderer.domElement);
 
  window.addEventListener('resize', onWindowResize, false);
}
 
function createOrbitControls() {
  controls = new OrbitControls(camera, renderer.domElement);
  controls.autoRotate = true;
  controls.autoRotateSpeed = 2.0;
}
 
function createWords() {
  const radius = 400;
  // const offsetX = -200
  words.forEach((word, idx) => {
    const phi = Math.acos(-1 + (2 * idx) / words.length);
    const theta = Math.sqrt(words.length * Math.PI) * phi;
 
    const element = document.createElement('div');
    element.className = 'element';
    element.style.color = wordColors[idx % wordColors.length];
    element.textContent = word;
 
    const object = new CSS3DObject(element);
    object.position.x = radius * Math.cos(theta) * Math.sin(phi);
    // object.position.x = radius * Math.cos(theta) * Math.sin(phi)+offsetX;
    object.position.y = radius * Math.sin(theta) * Math.sin(phi);
    object.position.z = radius * Math.cos(phi);
    object.lookAt(camera.position);
 
    scene.add(object);
  });
}
 
function createStaticLabel() {
  const element = document.createElement('div');
  element.className = 'static';
  element.textContent = '技术栈';
  staticLabel = new CSS3DObject(element);
  staticLabel.position.set(0, 0, 0);
  scene.add(staticLabel);
}
 
function render() {
  controls.update();
  scene.children.forEach(child => {
    if (child instanceof CSS3DObject) {
      child.lookAt(camera.position);
    }
  });
  staticLabel.lookAt(camera.position);  
 
  renderer.render(scene, camera);
}
 
function onWindowResize() {
  const aspect = window.innerWidth / window.innerHeight;
  camera.aspect = aspect;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}
 
onUnmounted(() => {
  window.removeEventListener('resize', onWindowResize, false);
});
</script>
 
<style>
#container {
  position: absolute;
  top: 0;
  left: 0;
  overflow: hidden;
  max-height: 100vh;
  max-width: 100vw;
}
.element {
  text-align: center;
  font-family: '微软雅黑', Arial, sans-serif;
  font-size: 28px;
  line-height: 1.1;
  user-select: none;
  transform: translate(-50%, -50%);
  width: 116px;
  height: 116px;
  line-height: 116px;
  border-radius: 50%;
  background: color-mix(in srgb, var(--command-panel) 46%, transparent);
  border: 1px solid color-mix(in srgb, var(--command-accent) 28%, transparent);
  box-shadow: inset 0 0 24px color-mix(in srgb, var(--command-accent) 6%, transparent);
  backdrop-filter: blur(2px);
}
.static {
  font-size: 44px;
  color: color-mix(in srgb, var(--command-accent) 72%, transparent);
  font-weight: 600;
}

@media (max-width: 720px) {
  .element {
    width: 82px;
    height: 82px;
    line-height: 82px;
    font-size: 20px;
  }

  .static {
    font-size: 36px;
  }
}
 
</style>
