import * as Cesium from 'cesium'

// Use the same initial imagery in all planning views while preserving Cesium's layer menu.
export function satelliteImagery(maximumLevel?: number) {
  return new Cesium.UrlTemplateImageryProvider({
    maximumLevel,
    url: 'https://services.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
    credit: 'Esri, Maxar, Earthstar Geographics, and the GIS User Community',
  })
}

export function satellitePicker() {
  const imagery = new Cesium.ProviderViewModel({
    name: '卫星影像', tooltip: 'Esri World Imagery',
    iconUrl: Cesium.buildModuleUrl('Widgets/Images/ImageryProviders/esriWorldImagery.png'),
    creationFunction: satelliteImagery,
  })
  // The installed Cesium bundle exports the picker factory without a TS declaration.
  const providers = Cesium as typeof Cesium & {
    createDefaultImageryProviderViewModels?: () => Cesium.ProviderViewModel[]
  }
  return {
    imageryProviderViewModels: [imagery, ...(providers.createDefaultImageryProviderViewModels?.() ?? [])],
    selectedImageryProviderViewModel: imagery,
  }
}
