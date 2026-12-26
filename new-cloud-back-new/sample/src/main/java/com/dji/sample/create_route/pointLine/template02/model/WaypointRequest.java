package com.dji.sample.create_route.pointLine.template02.model;

import com.fasterxml.jackson.annotation.JsonProperty;
import java.util.List;

public class WaypointRequest {
    @JsonProperty("waypoints")
    private List<Waypoint> waypoints;
    
    @JsonProperty("takeOffSecurityHeight")
    private Double takeOffSecurityHeight;
    
    @JsonProperty("globalTransitionalSpeed")
    private Double globalTransitionalSpeed;
    
    @JsonProperty("autoFlightSpeed")
    private Double autoFlightSpeed;
    
    @JsonProperty("isBuildingWayline")
    private Boolean isBuildingWayline;

    public List<Waypoint> getWaypoints() {
        return waypoints;
    }

    public void setWaypoints(List<Waypoint> waypoints) {
        this.waypoints = waypoints;
    }

    public Double getTakeOffSecurityHeight() {
        return takeOffSecurityHeight;
    }

    public void setTakeOffSecurityHeight(Double takeOffSecurityHeight) {
        this.takeOffSecurityHeight = takeOffSecurityHeight;
    }

    public Double getGlobalTransitionalSpeed() {
        return globalTransitionalSpeed;
    }

    public void setGlobalTransitionalSpeed(Double globalTransitionalSpeed) {
        this.globalTransitionalSpeed = globalTransitionalSpeed;
    }

    public Double getAutoFlightSpeed() {
        return autoFlightSpeed;
    }

    public void setAutoFlightSpeed(Double autoFlightSpeed) {
        this.autoFlightSpeed = autoFlightSpeed;
    }

    // 修复布尔类型字段的getter方法，符合JavaBean规范
    public Boolean isBuildingWayline() {
        return isBuildingWayline;
    }

    public void setIsBuildingWayline(Boolean isBuildingWayline) {
        this.isBuildingWayline = isBuildingWayline;
    }

    // 添加自定义的toString()方法
    @Override
    public String toString() {
        return "WaypointRequest{" +
                "waypoints=" + waypoints +
                ", takeOffSecurityHeight=" + takeOffSecurityHeight +
                ", globalTransitionalSpeed=" + globalTransitionalSpeed +
                ", autoFlightSpeed=" + autoFlightSpeed +
                ", isBuildingWayline=" + isBuildingWayline +
                '}';
    }

    // 静态内部类
    public static class Waypoint {
        @JsonProperty("coordinates")
        private Double[] coordinates; // 三维坐标：[经度, 纬度, 高度]
        
        @JsonProperty("index")
        private Integer index;

        // 无参构造函数
        public Waypoint() {
        }

        // 带参数的构造函数
        public Waypoint(Double[] coordinates, Integer index) {
            this.coordinates = coordinates;
            this.index = index;
        }

        // getter和setter方法
        public Double[] getCoordinates() {
            return coordinates;
        }

        public void setCoordinates(Double[] coordinates) {
            this.coordinates = coordinates;
        }

        public Integer getIndex() {
            return index;
        }

        public void setIndex(Integer index) {
            this.index = index;
        }

        // 添加自定义的toString()方法
        @Override
        public String toString() {
            return "Waypoint{" +
                    "coordinates=[" + (coordinates != null ? coordinates[0] + ", " + coordinates[1] + ", " + coordinates[2] : "null") + "]" +
                    ", index=" + index +
                    '}';
        }
    }
}