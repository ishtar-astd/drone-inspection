import { satelliteImagery } from '@/components/cesiumComponents/satellite'
import * as Cesium from 'cesium'

// Same Cesium globe, timeline and controls as FixedLine. No device or cloud API.
export function createViewer(container, timeline = true) {
  const viewer = new Cesium.Viewer(container, {
    timeline, animation: timeline,
    imageryProvider: false, baseLayerPicker: false, geocoder: false, homeButton: false,
    sceneModePicker: false, navigationHelpButton: false, fullscreenButton: false,
    infoBox: false, selectionIndicator: false, shouldAnimate: false,
  })
  viewer.scene.globe.baseColor = Cesium.Color.fromCssColorString(getComputedStyle(document.documentElement).getPropertyValue('--command-background').trim() || '#071722')

  // Closer views request tiles beyond the available local image resolution.
  viewer.imageryLayers.addImageryProvider(satelliteImagery(18))
  return viewer
}

export function plotInspection(viewer, flight, onProgress) {
  const { points, speed } = flight
  const positions = points.map(p => Cesium.Cartesian3.fromDegrees(p.longitude, p.latitude, p.height))
  const start = Cesium.JulianDate.fromIso8601('2020-03-09T23:10:00Z')
  const sample = new Cesium.SampledPositionProperty()
  const at = seconds => Cesium.JulianDate.addSeconds(start, seconds, new Cesium.JulianDate())
  const ground = Cesium.Cartesian3.fromDegrees(points[0].longitude, points[0].latitude, 0)
  sample.addSample(start, ground)
  const distance = positions.slice(1).reduce((sum, p, i) =>
    sum + Cesium.Cartesian3.distance(p, positions[i]), 0)
  const rate = Math.max(1, Math.ceil(distance / speed / 24))
  // Compress a full survey to roughly 24 seconds, with a two-second climb.
  let duration = 2 * rate
  positions.forEach((position,i) => {
    if (i) duration += Cesium.Cartesian3.distance(position, positions[i-1]) / speed
    sample.addSample(at(duration), position)
    viewer.entities.add({
      position,
      point: {
        pixelSize: 8, color: Cesium.Color.fromCssColorString('#c7d842'),
        outlineColor: Cesium.Color.fromCssColorString('#707923'), outlineWidth: 1,
      },
    })
  })
  viewer.entities.add({
    polyline: {
      positions, width: 4, arcType: Cesium.ArcType.NONE,
      material: new Cesium.PolylineOutlineMaterialProperty({
        color: Cesium.Color.WHITE, outlineColor: Cesium.Color.BLACK.withAlpha(.4), outlineWidth: 1,
      }),
    },
  })
  viewer.scene.frameState.creditDisplay.addDefaultCredit(new Cesium.Credit(
    'CesiumDrone © 2017–2018 Analytical Graphics, Inc. Mesh and textures by Ed Mackey. <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>'
  ))
  viewer.entities.add({
    position: sample,
    model: { uri: '/static/CesiumDrone.glb', scale: 1, minimumPixelSize: 80 },
    label: {
      text: 'UAV 01', font: 'bold 13px sans-serif', pixelOffset: new Cesium.Cartesian2(0,-38),
      showBackground: true, backgroundColor: Cesium.Color.fromCssColorString('#211a27').withAlpha(.92),
      fillColor: Cesium.Color.fromCssColorString('#ffd6ac'), disableDepthTestDistance: Number.POSITIVE_INFINITY,
    },
    orientation: new Cesium.VelocityOrientationProperty(sample),
    path: { leadTime: 0, resolution: 1, width: 5, material: Cesium.Color.CYAN },
  })
  const bounds = Cesium.BoundingSphere.fromPoints([...positions, ground])
  const pitch = Cesium.Math.toRadians(-49)
  const distanceToCenter = Math.max(110, bounds.radius * 1.14 / Math.sin(viewer.camera.frustum.fovy / 2))
  viewer.camera.viewBoundingSphere(bounds, new Cesium.HeadingPitchRange(0, pitch, distanceToCenter))
  viewer.camera.lookAtTransform(Cesium.Matrix4.IDENTITY)
  const clock = viewer.clock
  clock.startTime = start.clone()
  clock.stopTime = at(duration)
  clock.currentTime = start.clone()
  clock.clockRange = Cesium.ClockRange.CLAMPED
  clock.multiplier = rate
  viewer.timeline.zoomTo(start, clock.stopTime)
  return clock.onTick.addEventListener(() => {
    const seconds = Cesium.JulianDate.secondsDifference(clock.currentTime, start)
    const ended = Cesium.JulianDate.greaterThanOrEquals(clock.currentTime, clock.stopTime)
    if (ended && clock.multiplier > 0) clock.shouldAnimate = false
    const percent = ended ? 100 : Math.min(99, Math.max(0, Math.floor(seconds / duration * 100)))
    onProgress(seconds / rate, ended, clock.shouldAnimate, sample.getValue(clock.currentTime), percent)
  })
}
