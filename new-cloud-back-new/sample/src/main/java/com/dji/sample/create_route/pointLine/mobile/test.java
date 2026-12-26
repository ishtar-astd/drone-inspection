package com.dji.sample.create_route.pointLine.mobile;

import com.dji.sample.create_route.pointLine.mobile.gdalComponent;
public class test {
    public static void main(String[] args) {
        double longitude = 115.8;
        double latitude = 29.0;
        double elevation = gdalComponent.getElevation(longitude, latitude);
        
        if (!Double.isNaN(elevation)) {
            System.out.println("Elevation at the given coordinates is: " + elevation);
        } else {
            System.out.println("Failed to retrieve elevation or coordinates are outside the DEM bounds.");
        }
    }
}
