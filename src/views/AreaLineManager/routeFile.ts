import * as JSZip from 'jszip'
import type { HistoryRoute } from '@/api/postgresql/historyAPI'

const kmlMime = 'application/vnd.google-earth.kml+xml'
const kmzMime = 'application/vnd.google-earth.kmz'
const maxBytes = 16 * 1024 * 1024
const kmzPrefix = 'data:' + kmzMime + ';base64,'

export type RouteFile = Pick<HistoryRoute, 'lineType' | 'path'> & { line: string }
export type Position = [number, number, number?]

function saveAs(file: Blob, name: string) {
  const link = document.createElement('a')
  link.download = name
  link.href = URL.createObjectURL(file)
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 30000)
}

export function extractPoints(xml: string): Position[] {
  const doc = new DOMParser().parseFromString(xml, 'application/xml')
  if (doc.querySelector('parsererror') || doc.documentElement.localName !== 'kml') {
    throw new Error('无法读取 KML，请检查文件格式')
  }
  const coordinates = Array.from(doc.getElementsByTagNameNS('*', 'coordinates'))
  // DJI templates store ordered Points. A standard KML route can be a LineString.
  const points = coordinates.filter(node => node.parentElement?.localName === 'Point')
  const lines = coordinates.filter(node => node.parentElement?.localName === 'LineString')
  const values = (points.length >= 2 ? points : lines).flatMap(node => {
    const placemark = node.parentElement?.parentElement
    const wpml = placemark?.getElementsByTagNameNS('*', 'executeHeight')[0] ||
      placemark?.getElementsByTagNameNS('*', 'height')[0]
    return (node.textContent?.trim().split(/\s+/) || []).map(value => ({ value, height: wpml?.textContent }))
  })
  if (values.length < 2) throw new Error('文件中没有可预览的航线，请提供至少两个航点')
  return values.map(({ value, height }) => {
    const [x, y, z] = value.split(',')
    if (!x || !y || !Number.isFinite(+x) || !Number.isFinite(+y) || Math.abs(+x) > 180 || Math.abs(+y) > 90) {
      throw new Error('航点经纬度无效，请检查 KML 坐标')
    }
    const altitude = z || height
    return altitude && Number.isFinite(+altitude) ? [+x, +y, +altitude] : [+x, +y]
  })
}

export function plannedRoute(points: Position[], height: number, mode = 'relative'): RouteFile {
  const coords = points.map(([lon, lat, z]) => [lon, lat, z ?? height].join(',')).join(' ')
  const line = `<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2"><Document><Placemark>
<LineString><altitudeMode>${mode === 'absolute' ? 'absolute' : 'relativeToGround'}</altitudeMode><coordinates>${coords}</coordinates></LineString>
</Placemark></Document></kml>`
  extractPoints(line)
  return { line, lineType: 'kml', path: null }
}

export async function unpackKml(file: Blob, forPreview = false) {
  if (file.size > maxBytes) throw new Error('请选择不超过 16 MB 的航线文件')
  const zip = await JSZip.loadAsync(file).catch(() => { throw new Error('无法解压 KMZ，请检查文件是否完整') })
  const entries = zip.file(/\.kml$/i)
  // Some DJI exports have an empty template and keep the flight path only in WPML.
  const flight = forPreview && zip.file(/waylines\.wpml$/i)[0]
  const entry = flight || entries.find(entry => /(^|\/)(template|doc)\.kml$/i.test(entry.name)) || entries[0]
  if (!entry) throw new Error('KMZ 中没有 KML 文件')
  // Bound decompression even when a small archive contains an oversized KML.
  const stream = (entry as JSZip.JSZipObject & {
    internalStream(type: 'uint8array'): JSZip.JSZipStreamHelper<Uint8Array>
  }).internalStream('uint8array')
  const chunks: Uint8Array[] = []
  let size = 0
  return new Promise<string>((resolve, reject) => {
    stream.on('data', bytes => {
      size += bytes.length
      if (size > maxBytes) {
        stream.pause()
        reject(new Error('解压后的 KML 超过 16 MB'))
      } else chunks.push(bytes)
    }).on('error', reject).on('end', () => {
      resolve(new Blob(chunks).text())
    }).resume()
  })
}

export async function importRoute(file: File): Promise<RouteFile> {
  if (!/\.km[lz]$/i.test(file.name)) throw new Error('请选择 KML 或 KMZ 文件')
  if (file.size > maxBytes) throw new Error('请选择不超过 16 MB 的航线文件')
  const compressed = /\.kmz$/i.test(file.name)
  const xml = compressed ? await unpackKml(file, true) : await file.text()
  extractPoints(xml)
  // Keep the original archive, including WPML and any associated resources.
  const line = compressed ? await new Promise<string>((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(kmzPrefix + String(reader.result).split(',')[1])
    reader.onerror = () => reject(new Error('读取 KMZ 失败'))
    reader.readAsDataURL(file)
  }) : xml
  return { line, lineType: compressed ? 'kmz' : 'kml', path: file.name }
}

function routeBlob(route: HistoryRoute) {
  const line = route.line
  if (line?.startsWith(kmzPrefix)) {
    const bytes = Uint8Array.from(atob(line.slice(kmzPrefix.length)), c => c.charCodeAt(0))
    return new Blob([bytes], { type: kmzMime })
  }
  if (line?.trimStart().startsWith('<')) return new Blob([line], { type: kmlMime })
  throw new Error('该记录仅含旧文件路径，请重新导入原始 KML 或 KMZ')
}

export function downloadKml(xml: string, name: string) {
  saveAs(new Blob([xml], { type: kmlMime }), name.replace(/\.kmz$/i, '') + '.kml')
}

export function downloadRoute(route: HistoryRoute) {
  const blob = routeBlob(route)
  const ext = blob.type === kmzMime ? '.kmz' : '.kml'
  saveAs(blob, route.name.replace(/\.km[lz]$/i, '') + ext)
}

export async function routePoints(route: HistoryRoute) {
  const blob = routeBlob(route)
  return extractPoints(blob.type === kmzMime ? await unpackKml(blob, true) : await blob.text())
}
