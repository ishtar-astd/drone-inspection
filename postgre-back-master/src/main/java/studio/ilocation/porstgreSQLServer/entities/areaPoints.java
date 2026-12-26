package studio.ilocation.porstgreSQLServer.entities;

public class areaPoints {
    private Integer id;
    private Integer califlightenable;
    private Integer inclinedgimbalpitch;
    private Double inclinedflightspeed;
    private String shoottype;
    private Integer direction;
    private Integer margin;
    private Double ellipsoidheight;
    private Double height;
    private String polygon; 
    private Double overlap;
    public Integer getId() {
        return id;
    }
    public void setId(Integer id) {
        this.id = id;
    }
    public Integer getCaliflightenable() {
        return califlightenable;
    }
    public void setCaliflightenable(Integer califlightenable) {
        this.califlightenable = califlightenable;
    }
    public Integer getInclinedgimbalpitch() {
        return inclinedgimbalpitch;
    }
    public void setInclinedgimbalpitch(Integer inclinedgimbalpitch) {
        this.inclinedgimbalpitch = inclinedgimbalpitch;
    }
    public Double getInclinedflightspeed() {
        return inclinedflightspeed;
    }
    public void setInclinedflightspeed(Double inclinedflightspeed) {
        this.inclinedflightspeed = inclinedflightspeed;
    }
    public String getShoottype() {
        return shoottype;
    }
    public void setShoottype(String shoottype) {
        this.shoottype = shoottype;
    }
    public Integer getDirection() {
        return direction;
    }
    public void setDirection(Integer direction) {
        this.direction = direction;
    }
    public Integer getMargin() {
        return margin;
    }
    public void setMargin(Integer margin) {
        this.margin = margin;
    }
    public Double getEllipsoidheight() {
        return ellipsoidheight;
    }
    public void setEllipsoidheight(Double ellipsoidheight) {
        this.ellipsoidheight = ellipsoidheight;
    }
    public Double getHeight() {
        return height;
    }
    public void setHeight(Double height) {
        this.height = height;
    }
    public String getPolygon() {
        return polygon;
    }
    public void setPolygon(String polygon) {
        this.polygon = polygon;
    }
    public Double getOverlap() {
        return overlap;
    }
    public void setOverlap(Double overlap) {
        this.overlap = overlap;
    }
}
