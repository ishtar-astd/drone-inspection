import { defineConfig, loadEnv } from 'vite'
import { request } from 'node:http'
import vue from '@vitejs/plugin-vue'
import path from 'path'
//svg插件
import { createSvgIconsPlugin } from 'vite-plugin-svg-icons'
// cesium导入
import cesium from 'vite-plugin-cesium'
// mock插件提供方法
import { viteMockServe } from 'vite-plugin-mock'
// 点击元素打开ide跳转对应源码插件
import { codeInspectorPlugin } from 'code-inspector-plugin';
// pilot端调试用的vconsole插件
import { ipConfig } from './src/types/server-ip'
import { viteVConsole } from 'vite-plugin-vconsole'
const cloudApi = `http://${ipConfig.ip}:8004`

export default defineConfig(({ command, mode }) => {
  // Only the local development server supports legacy direct broker/storage access.
  const local = command === 'serve' && mode === 'development'
    ? loadEnv(mode, process.cwd(), ['LOCAL_', 'DEEPSEEK_', 'MOCK_']) : {}
  if (local.MOCK_PASSWORD) process.env.MOCK_PASSWORD = local.MOCK_PASSWORD
  const devFields = ['LOCAL_MQTT_USERNAME', 'LOCAL_MQTT_PASSWORD', 'LOCAL_MINIO_ACCESS_KEY', 'LOCAL_MINIO_SECRET_KEY']
  const devDefines = Object.fromEntries(devFields.map(key =>
    ['import.meta.env.' + key, JSON.stringify(local[key] || '')]))

  return {
    plugins: [
    {
      name: 'local-chat',
      configureServer(server) {
        server.middlewares.use('/local-api/chat', async (req, res) => {
          const origin = 'http://' + req.headers.host
          if (req.method !== 'POST' || !['127.0.0.1:8086', 'localhost:8086'].includes(req.headers.host || '')
              || req.headers.origin !== origin || req.headers['content-type'] !== 'application/json'
              || !['127.0.0.1', '::1', '::ffff:127.0.0.1'].includes(req.socket.remoteAddress || '')) {
            res.writeHead(403).end()
            return
          }
          if (!local.DEEPSEEK_API_KEY) {
            res.writeHead(503).end()
            return
          }
          try {
            let body = ''
            req.setEncoding('utf8')
            for await (const chunk of req) {
              body += chunk
              if (body.length > 64000) { res.writeHead(413).end(); return }
            }
            const { messages } = JSON.parse(body)
            if (!Array.isArray(messages)) { res.writeHead(400).end(); return }
            const response = await fetch('https://api.deepseek.com/chat/completions', {
              method: 'POST', redirect: 'error', signal: AbortSignal.timeout(60000),
              headers: { 'Content-Type': 'application/json', Authorization: 'Bearer ' + local.DEEPSEEK_API_KEY },
              body: JSON.stringify({ model: 'deepseek-chat', messages })
            })
            if (!response.ok) { res.writeHead(502).end(); return }
            const result = await response.json()
            res.writeHead(200, { 'Content-Type': 'application/json' }).end(JSON.stringify({ choices: result.choices }))
          } catch { res.writeHead(502).end() }
        })
      }
    },
    {
      name: 'login-readiness',
      configureServer(server) {
        // Vite answers browser OPTIONS locally. Probe the Spring service directly,
        // without user credentials or repeated proxy errors during a cold start.
        server.middlewares.use('/__login-ready', (_req, res) => {
          const finish = (ready: boolean) => {
            if (res.writableEnded) return
            res.setHeader('Cache-Control', 'no-store')
            res.setHeader('Content-Type', 'application/json')
            res.end(JSON.stringify({ ready }))
          }
          const probe = request(cloudApi + '/manage/api/v1/login', { method: 'OPTIONS' }, reply => {
            reply.resume()
            finish(reply.statusCode === 200 && /\bPOST\b/.test(String(reply.headers['access-control-allow-methods'])))
          })
          probe.on('error', () => finish(false))
          probe.setTimeout(2000, () => probe.destroy())
          probe.end()
        })
      },
    },
    vue(),
    cesium(),
    createSvgIconsPlugin({
      iconDirs: [path.resolve(process.cwd(), "src/assets/images/svg")],
      symbolId: "icon-[dir]-[name]",
    }),
    // 使用vite-plugin-mock插件
    viteMockServe({
      // enable: command === 'serve',
      mockPath: "./mock",
      enable: true,
      // localEnabled:command === 'serve',

      // mockPath: "./mock",
      // localEnabled: true,
      // mockPath: "./mock",
      // enable: true,
    }),
    //使用code-inspector-plugin插件
    codeInspectorPlugin({
      bundler: 'vite',
    }),    
    viteVConsole({
      entry: path.resolve(__dirname, './src/main.ts'), // 入口文件
      localEnabled: process.env.COMMAND === 'serve', // serve开发环境下
      // enabled: command !== 'serve' || mode === 'test', // 打包环境下/发布测试包,
      config: { // vconsole 配置项
        maxLogNumber: 1000,
        theme: 'light'
      }
    }),
    ],
    server: {
      open: true,
      host: `${ipConfig.ip}`,
      port: 8086,
      strictPort: true,
      // Windows locks media briefly while the standalone inspection build copies it.
      watch: { ignored: ['**/inspection-dist/**', '**/.artifacts/**'] },
      proxy:{
        // Django 在 8005，识别和媒体请求先于 DJI Cloud API 匹配。
        '^/api/(?:csrf|push_stream|open_status|close_status|danger_areas|api4)(?:/|\\?|$)': {
          target: `http://${ipConfig.ip}:8005`,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, '')
        },
        // 仅匹配 /api 路径段，避免截获 /api1 和 /api2。
        '^/api(?:/|\\?|$)': {
          target: cloudApi,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api/, '')
        },
        // 代理到第一个后端服务
        '/api1': {
          target: `http://${ipConfig.ip}:6789`,
          changeOrigin: true,
          rewrite: (path) => path.replace(/^\/api1/, '')
        },
        // 直接代理到第二个后端服务的根路径
        '/api2': {
          target: `http://${ipConfig.ip}:8888`,
          changeOrigin: true,
          // 由于不需要/api2前缀，可以不重写路径，或者重写为空
          rewrite: (path) => path
        },
         '/server': {
        target: 'https://192.168.247.244',
        changeOrigin: true,
        secure: false, // 忽略证书错误
        rewrite: (path) => path,
      },
      }
    },
    //修改路径
    cacheDir: path.resolve(__dirname, '.vite-cache'),
    resolve: {
      alias: {
        "@": path.resolve("./src"), // 相对路径别名配置，使用 @ 代替 src
        find: '/@',
        replacement: path.resolve(__dirname, './src'),
      }
    },
    //scss全局变量配置
    css: {
      preprocessorOptions: {
        scss: {
          javascriptEnabled: true,
          additionalData: '@import"./src/styles/variable.scss";',
        },
      },
    },
    define: {
      ...devDefines,
      'process.env': {}
    },
    // // dataV全局配置 
    // optimizeDeps: {
    //   include: [
    //     "@jiaminghi/c-render",
    //     "@jiaminghi/c-render/lib/plugin/util",
    //     "@jiaminghi/charts/lib/util/index",
    //     "@jiaminghi/charts/lib/util",
    //     "@jiaminghi/charts/lib/extend/index",
    //     "@jiaminghi/charts",
    //     "@jiaminghi/color",
    //   ],
    // },
  }


})
