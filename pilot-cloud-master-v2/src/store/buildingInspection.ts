import { defineStore } from 'pinia'
import { area, pointOnFeature } from '@turf/turf'
import type { Feature, Point, Polygon } from 'geojson'

type Geometry = Point | Polygon
export const reviewStates = ['待核查', '已核查', '已排除'] as const
export type ReviewState = typeof reviewStates[number]
export interface BuildingFinding {
  id: string
  category: string
  location: string
  geometry: Geometry
  confidence: number | null
  date: string
  image: string
  status: ReviewState
  remarks: string
}

const storageKey = 'buildingInspection.findings.v1'
export const resultUrl = (import.meta.env.VITE_GIS_RESULT_URL as string | undefined)?.trim()
export const detectionWsUrl = (import.meta.env.VITE_BUILDING_DETECTION_WS as string | undefined)?.trim()

function validCoordinate(coordinate: unknown): coordinate is number[] {
  return Array.isArray(coordinate) && coordinate.length >= 2 && coordinate.every(Number.isFinite)
    && Math.abs(coordinate[0]) <= 180 && Math.abs(coordinate[1]) <= 90
}

function fallbackId(geometry: Geometry, category: string, date: string) {
  let hash = 14695981039346656037n
  for (const character of JSON.stringify([geometry, category, date])) {
    hash = BigInt.asUintN(64, (hash ^ BigInt(character.codePointAt(0) ?? 0)) * 1099511628211n)
  }
  return `building-${hash.toString(16)}`
}

export function parseBuildingFindings(payload: unknown): BuildingFinding[] {
  const input = payload as { type?: string; features?: unknown[]; crs?: unknown } | null
  if (input?.crs) throw new Error('请将坐标转换为 WGS84 后导入。')
  const features = input?.type === 'FeatureCollection' ? input.features : [payload]
  if (!Array.isArray(features)) throw new Error('文件缺少 GeoJSON 要素列表。')
  return features.map((value, index) => {
    const item = value as Feature<Geometry> | null
    const geometry = item?.geometry
    const validPoint = geometry?.type === 'Point' && validCoordinate(geometry.coordinates)
    const validPolygon = geometry?.type === 'Polygon' && Array.isArray(geometry.coordinates)
      && geometry.coordinates.length > 0 && geometry.coordinates.every(ring => Array.isArray(ring)
        && ring.length >= 4 && ring.every(validCoordinate)
        && ring[0][0] === ring[ring.length - 1][0] && ring[0][1] === ring[ring.length - 1][1])
      && area(geometry) > 0
    if (item?.type !== 'Feature' || !geometry || (!validPoint && !validPolygon)) {
      throw new Error(`第 ${index + 1} 条线索需要 WGS84 点或闭合多边形。`)
    }
    const props = item.properties ?? {}
    const text = (field: string) => typeof props[field] === 'string' ? props[field].trim() as string : ''
    const category = text('category') || '疑似违章建筑'
    const location = text('location') || text('title') || text('community')
    const dateText = text('date')
    const day = dateText.slice(0, 10)
    const parsedDay = new Date(`${day}T00:00:00Z`)
    const date = /^\d{4}-\d{2}-\d{2}(?:$|[T ])/.test(dateText) && Number.isFinite(parsedDay.getTime()) && parsedDay.toISOString().slice(0, 10) === day ? day : ''
    const image = text('image')
    const id = item.id ?? props.id
    return {
      id: typeof id === 'number' || (typeof id === 'string' && id.trim()) ? String(id).trim() : fallbackId(geometry, category, date),
      category, location, geometry, date,
      confidence: typeof props.confidence === 'number' && props.confidence >= 0 && props.confidence <= 1 ? props.confidence : null,
      image: /^https:\/\/|^\/(?!\/)/.test(image) ? image : '',
      status: '待核查', remarks: '',
    }
  })
}

export function findingCoordinate(finding: BuildingFinding) {
  return finding.geometry.type === 'Point' ? finding.geometry.coordinates : pointOnFeature(finding.geometry).geometry.coordinates
}

export function findingArea(finding: BuildingFinding) {
  return finding.geometry.type === 'Polygon' ? area(finding.geometry) : null
}

export function findingCounts(findings: BuildingFinding[], field: 'category' | 'location' | 'status' | 'date') {
  const counts = new Map<string, number>()
  for (const item of findings) {
    const key = item[field] || '未登记'
    counts.set(key, (counts.get(key) ?? 0) + 1)
  }
  return [...counts].map(([name, value]) => ({ name, value }))
}

function readFindings(): BuildingFinding[] {
  try {
    const parsed: unknown = JSON.parse(localStorage.getItem(storageKey) ?? '[]')
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

export const useBuildingInspection = defineStore('buildingInspection', {
  state: () => ({ findings: readFindings() }),
  getters: {
    latestDate: state => state.findings.map(finding => finding.date).sort().pop() || '',
    pendingCount: state => state.findings.filter(finding => finding.status === '待核查').length,
  },
  actions: {
    importResults(payload: unknown) {
      const incoming = parseBuildingFindings(payload)
      const findings = new Map(this.findings.map(finding => [finding.id, finding]))
      for (const item of incoming) {
        const previous = findings.get(item.id)
        findings.set(item.id, previous ? { ...item, status: previous.status, remarks: previous.remarks } : item)
      }
      this.save([...findings.values()])
      return incoming.length
    },
    review(id: string, status: ReviewState, remarks: string) {
      this.save(this.findings.map(item => item.id === id ? { ...item, status, remarks } : item))
    },
    save(findings: BuildingFinding[]) {
      localStorage.setItem(storageKey, JSON.stringify(findings))
      this.findings = findings
    },
  },
})
