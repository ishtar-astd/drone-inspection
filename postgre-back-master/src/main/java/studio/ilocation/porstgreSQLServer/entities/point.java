package studio.ilocation.porstgreSQLServer.entities;

import javax.persistence.Entity;
import javax.persistence.GeneratedValue;
import javax.persistence.GenerationType;
import javax.persistence.Id;

@Entity
// 航点航线实体类
public class point {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private int id;
    private int index;
    private int useGlobalHeight;
    private double ellipsoidHeight;
    private double height;
    private int useGlobalSpeed;
    private int waypointSpeed;
    private int useGlobalHeadingParam;
    private int useGlobalTurnParam;
    private int useStraightLine;
    private double gimbalPitchAngle;
    private int isRisky;
    private String point;

    public String getPoint() {
        return point;
    }

    public void setPoint(String point) {
        this.point = point;
    }

    // Getters and Setters for id
    public int getId() {
        return id;
    }

    public void setId(int id) {
        this.id = id;
    }
    // Getters and Setters for index
    public int getIndex() {
        return index;
    }

    public void setIndex(int index) {
        this.index = index;
    }

    // Getters and Setters for useGlobalHeight
    public int getUseGlobalHeight() {
        return useGlobalHeight;
    }

    public void setUseGlobalHeight(int useGlobalHeight) {
        this.useGlobalHeight = useGlobalHeight;
    }

    // Getters and Setters for ellipsoidHeight
    public double getEllipsoidHeight() {
        return ellipsoidHeight;
    }

    public void setEllipsoidHeight(double ellipsoidHeight) {
        this.ellipsoidHeight = ellipsoidHeight;
    }

    // Getters and Setters for height
    public double getHeight() {
        return height;
    }

    public void setHeight(double height) {
        this.height = height;
    }

    // Getters and Setters for useGlobalSpeed
    public int getUseGlobalSpeed() {
        return useGlobalSpeed;
    }

    public void setUseGlobalSpeed(int useGlobalSpeed) {
        this.useGlobalSpeed = useGlobalSpeed;
    }

    // Getters and Setters for waypointSpeed
    public int getWaypointSpeed() {
        return waypointSpeed;
    }

    public void setWaypointSpeed(int waypointSpeed) {
        this.waypointSpeed = waypointSpeed;
    }

    // Getters and Setters for useGlobalHeadingParam
    public int getUseGlobalHeadingParam() {
        return useGlobalHeadingParam;
    }

    public void setUseGlobalHeadingParam(int useGlobalHeadingParam) {
        this.useGlobalHeadingParam = useGlobalHeadingParam;
    }

    // Getters and Setters for useGlobalTurnParam
    public int getUseGlobalTurnParam() {
        return useGlobalTurnParam;
    }

    public void setUseGlobalTurnParam(int useGlobalTurnParam) {
        this.useGlobalTurnParam = useGlobalTurnParam;
    }

    // Getters and Setters for useStraightLine
    public int getUseStraightLine() {
        return useStraightLine;
    }

    public void setUseStraightLine(int useStraightLine) {
        this.useStraightLine = useStraightLine;
    }

    // Getters and Setters for gimbalPitchAngle
    public double getGimbalPitchAngle() {
        return gimbalPitchAngle;
    }

    public void setGimbalPitchAngle(double gimbalPitchAngle) {
        this.gimbalPitchAngle = gimbalPitchAngle;
    }

    // Getters and Setters for isRisky
    public int getIsRisky() {
        return isRisky;
    }

    public void setIsRisky(int isRisky) {
        this.isRisky = isRisky;
    } 
}
