package com.dji.sample.create_route.obliquePhotogrammetric.ortho.model;

public class orthoParam {
    private Double[] coordinates;
    private int index;

    public orthoParam(Double[] coordinates, int index) {
        this.coordinates = coordinates;
        this.index = index;
    }

    public Double[] getCoordinates() {
        return coordinates;
    }

    public int getIndex() {
        return index;
    }
}