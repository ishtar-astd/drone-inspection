import http from "./axios";

export function getHistoryList() {
  return http({
    url: "/uavRouter/getHistoryPoints",
    method: "get",
  });
}

export function getHistoryById(id: number) {
    return http({
        url: `/uavRouter/getHistoryPointsById/${id}`,
        method: "get",
    });
}

export function insertHistory(data: JSON) {
    return http({
        url: "/uavRouter/insertNewHistoryPoints",
        method: "post",
        data,
    });
}

export function deleteHistoryById(id: number) {
    return http({
        url: `/uavRouter/deleteHistoryPointsById/${id}`,
        method: "delete",
        params: { id },
    });
}

export function updateHistory(data: JSON) {
    return http({
        url: "/uavRouter/updateHistoryPoints",
        method: "put",
        data,
        headers: {
            'Content-Type': 'application/json'
        }
    });
}
