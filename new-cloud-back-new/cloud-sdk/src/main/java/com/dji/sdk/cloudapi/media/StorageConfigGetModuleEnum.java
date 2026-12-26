package com.dji.sdk.cloudapi.media;

import com.dji.sdk.exception.CloudSDKException;
import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonValue;

import java.util.Arrays;

/**
 * @author sean
 * @version 1.7
 * @date 2023/6/27
 */
public enum StorageConfigGetModuleEnum {

    MEDIA(0);

    private final int module;

    StorageConfigGetModuleEnum(int module) {
        this.module = module;
    }

    @JsonValue
    public int getModule() {
        return module;
    }

    @JsonCreator
    public static StorageConfigGetModuleEnum find(int module) {
        try {
            return Arrays.stream(values())
                    .filter(moduleEnum -> moduleEnum.module == module)
                    .findAny()
                    .orElse(MEDIA);
        } catch (Exception e) {
            // Ignore unknown module or any error and fall back to MEDIA per DJI support recommendation
            return MEDIA;
        }
    }
}
