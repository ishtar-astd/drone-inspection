package com.dji.sample.create_route.pointLine.mobile;

import org.gdal.gdal.Dataset;
import org.gdal.gdal.gdal;
import org.gdal.gdalconst.gdalconstConstants;
import org.gdal.gdal.Band;

public class gdalComponent {
        static {
        gdal.AllRegister();
    }

    public static double getElevation(double longitude, double latitude) {
        // 打开DEM文件
        Dataset demDataset = gdal.Open("C:\\Users\\wyk31\\Desktop\\dem\\ASTGTMV003_N28E115_dem.tif", gdalconstConstants.GA_ReadOnly);
        if (demDataset == null) {
            System.err.println("Failed to open DEM file.");
            return Double.NaN; // 返回NaN表示无法获取高程
        }

        // 获取第一波段
        Band demBand = demDataset.GetRasterBand(1);

        // 获取DEM的地理变换参数
        double[] geoTransform = demDataset.GetGeoTransform();
        double xOrigin = geoTransform[0];
        double yOrigin = geoTransform[3];
        double pixelWidth = geoTransform[1];
        double pixelHeight = geoTransform[5]; // 可能是正数或负数

        // 计算行列号
        int col = (int)((longitude - xOrigin) / pixelWidth);
        int row = (int)((yOrigin - latitude) / pixelHeight);
        // 检查行列号是否在图像范围内
        if (col >= 0 && col < demDataset.GetRasterXSize() && row >= 0 && row < demDataset.GetRasterYSize()) {
            // 读取高程信息
            double[] buffer = new double[1];
            demBand.ReadRaster(col, row, 1, 1, gdalconstConstants.GDT_Float64, buffer);
            double elevationValue = buffer[0];
            return elevationValue;
        } else {
            System.err.println("Coordinates are outside the DEM bounds.");
            return Double.NaN; // 返回NaN表示坐标超出范围
        }
    }
}
