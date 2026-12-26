package com.dji.sdk.cloudapi.property;

import com.fasterxml.jackson.annotation.JsonProperty;
import com.dji.sdk.cloudapi.device.WirelessLink;
import com.fasterxml.jackson.annotation.JsonInclude;
import com.fasterxml.jackson.annotation.JsonInclude.Include;

import java.util.List;

/**
 * @author sean
 * @version 1.3
 * @date 2022/11/3
 */
@JsonInclude(Include.NON_NULL) // 确保只序列化非空字段
public class WirelessLinkTopo {

    @JsonProperty("wireless_links")
    private List<WirelessLink> wirelessLinks;

    public WirelessLinkTopo() {
    }

    @Override
    public String toString() {
        return "WirelessLinkTopo{" +
                "wirelessLinks=" + wirelessLinks +
                '}';
    }

    public List<WirelessLink> getWirelessLinks() {
        return wirelessLinks;
    }

    public WirelessLinkTopo setWirelessLinks(List<WirelessLink> wirelessLinks) {
        this.wirelessLinks = wirelessLinks;
        return this;
    }
}