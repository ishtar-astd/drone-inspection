import { createApp } from 'vue'
import App from './App.vue'
import '../src/styles/command.scss'
import './style.css'

import { checkModel } from './media'

async function openInspection() {
  const preview = window.self === window.top && !location.search.includes('offline')
  const platform = 'http://127.0.0.1:8092/#/planeRoute/inspection-demo'
  if (preview && (location.port === '8092' || (location.protocol === 'file:' && await checkModel()))) {
    location.replace(platform)
    return
  }
  createApp(App).mount('#app')
}
openInspection()
