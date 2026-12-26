// A self-contained file also works from file:// without a running map or API service.
import { build } from 'vite'
import { readFile, writeFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'

const root = fileURLToPath(new URL('.', import.meta.url))
const [bundle] = await build({
  root,
  build: {
    lib: { entry: root + 'main.ts', name: 'InspectionDemo', formats: ['iife'] },
    write: false,
    minify: 'esbuild',
  },
  define: { 'process.env.NODE_ENV': '"production"' },
})
const script = bundle.output.find(item => item.type === 'chunk').code
const css = bundle.output.find(item => item.fileName.endsWith('.css')).source
const template = await readFile(root + 'index.html', 'utf8')
const html = template.replace('</head>', () => '<style>' + css + '</style></head>')
  .replace(/<script type="module".*?<\/script>/, () =>
    '<script>' + script.replace(/<\/script/gi, '<\\/script') + '</script>')
await writeFile(root + '../public/inspection-demo.html', html)
console.log('Generated public/inspection-demo.html')
