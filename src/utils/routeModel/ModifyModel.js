import FileSaver from "file-saver";

export function getModifyRouterWithHeight(array){
    const modifyArray = array.map(item => {
        return {"longitude": item[0], "latitude": item[1], "height": item[2]}
    })
    console.log(modifyArray)

    // 生成json文件
    let data = JSON.stringify(modifyArray);
    let blob = new Blob([data], { type: "application/json" });
    FileSaver.saveAs(blob, `模拟航线.json`);

    return modifyArray
}

export function getModifyRouter(array,relativeHeight){
    const modifyArray = array.map(item => {
        return {"longitude": item[0], "latitude": item[1], "height": relativeHeight}
    })
    console.log(modifyArray)

    let data = JSON.stringify(modifyArray);
    let blob = new Blob([data], { type: "application/json" });
    FileSaver.saveAs(blob, `模拟航线.json`);

    return modifyArray
}
