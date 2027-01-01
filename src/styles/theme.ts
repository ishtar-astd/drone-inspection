import { ref } from 'vue'

export const themes = [
  { key: 'classic', name: '暮色紫金', palette: ['#28202e', '#796483', '#efbd89'] },
  { key: 'chart', name: '深蓝航图', palette: ['#0a1d2c', '#155273', '#53e4eb'] },
  { key: 'sky', name: '晴空白', palette: ['#ffffff', '#c3e5ff', '#1765ce'] },
  { key: 'rhine', name: '莱茵生命', palette: ['#f5f6f2', '#25332e', '#c9f153'] },
] as const

const storageKey = 'inspection-theme-rhine-lab'
export const defaultTheme: typeof themes[number]['key'] = 'rhine'
const selected = localStorage.getItem(storageKey)
export const currentTheme = ref(themes.find(t => t.key === selected) ?? themes.find(t => t.key === defaultTheme)!)
document.documentElement.dataset.theme = currentTheme.value.key

export function applyTheme(theme: typeof themes[number]) {
  currentTheme.value = theme
  document.documentElement.dataset.theme = theme.key
  localStorage.setItem(storageKey, theme.key)
}
