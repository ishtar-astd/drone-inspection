package studio.ilocation.porstgreSQLServer.entities;

public class TDArea {
    private int id;
    private double[][] pointArray; // 使用驼峰命名和 double 类型
    private double[][] jdArray;    // 使用驼峰命名和 double 类型

    public int getId() {
        return id;
    }

    public void setId(int id) {
        this.id = id;
    }

    public double[][] getPointArray() { // 使用驼峰命名
        return pointArray;
    }

    public void setPointArray(double[][] pointArray) { // 使用驼峰命名
        this.pointArray = pointArray;
    }

    public double[][] getJdArray() { // 使用驼峰命名
        return jdArray;
    }

    public void setJdArray(double[][] jdArray) { // 使用驼峰命名
        this.jdArray = jdArray;
    }
}