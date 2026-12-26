package com.dji.sample.create_route.pointLine.mobile.model;

import java.util.List;

public class WaypointRequest {
    private List<Waypoint> waypoints;

    public List<Waypoint> getWaypoints() {
        return waypoints;
    }

    public void setWaypoints(List<Waypoint> waypoints) {
        this.waypoints = waypoints;
    }

    // 静态内部类
    public static class Waypoint {
        private Double[] coordinates;
        private Double height;
        private Integer index;

        // 无参构造函数
        public Waypoint() {
        }

        // 带参数的构造函数
        public Waypoint(Double[] coordinates,Double height, Integer index) {
            this.coordinates = coordinates;
            this.height = height;
            this.index = index;
        }

        // getter和setter方法
        public Double[] getCoordinates() {
            return coordinates;
        }

        public void setCoordinates(Double[] coordinates) {
            this.coordinates = coordinates;
        }
        public Double getHeight() {
            return height;
        }

        public void setHeight(Double height) {
            this.height = height;
        }

        public Integer getIndex() {
            return index;
        }

        public void setIndex(Integer index) {
            this.index = index;
        }
    }
}
