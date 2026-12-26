// 计算重心
function calculateCentroid(points) {
  if (points.length === 0) {
    throw new Error('Points array cannot be empty');
  }

  let totalLon = 0;
  let totalLat = 0;

  points.forEach(point => {
    if (isNaN(point.lon) || isNaN(point.lat)) {
      throw new Error('Invalid point coordinates');
    }
    totalLon += point.lon;
    totalLat += point.lat;
  });

  return {
    lon: totalLon / points.length,
    lat: totalLat / points.length,
  };
}

// 计算新的顶点
export function expandPoints(points, expansionFactor) {
  const centroid = calculateCentroid(points);
  return points.map(point => {
    const dx = point.lon - centroid.lon;
    const dy = point.lat - centroid.lat;
    return {
      lon: centroid.lon + (1 + expansionFactor) * dx,
      lat: centroid.lat + (1 + expansionFactor) * dy,
      hei: point.hei, // 高度保持不变
    };
  });
}