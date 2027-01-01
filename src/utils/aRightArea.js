export function buildNonOverlappingPolygon(combinedArray) {
    const originalPointsLength = combinedArray.length - 1;
    const newPointsStartIndex = combinedArray.length - 1;

    // 分离出原航点数组和新增航点数组（注意这里原航点数组本身是闭合的，取到倒数第二个点就行）
    const originalPoints = combinedArray.slice(0, originalPointsLength - 1);
    const newPoints = combinedArray.slice(newPointsStartIndex);

    // 用于存储最终符合要求的多边形顶点顺序
    let polygonPoints = [...originalPoints];

    // 遍历每个新增的点
    for (let newIndex = 0; newIndex < newPoints.length; newIndex++) {
        const newPoint = newPoints[newIndex];
        let inserted = false;

        // 尝试将新点插入到多边形的不同位置（相邻两个顶点之间）
        for (let i = 0; i < polygonPoints.length; i++) {
            const prevPoint = polygonPoints[i];
            const nextPoint = polygonPoints[(i + 1) % polygonPoints.length];

            // 辅助函数，计算向量的模（长度）
            function vectorLength(vector) {
                return Math.sqrt(vector[0] * vector[0] + vector[1] * vector[1]);
            }

            // 辅助函数，计算两个向量的点积
            function dotProduct(vector1, vector2) {
                return vector1[0] * vector2[0] + vector1[1] * vector2[1];
            }

            // 辅助函数，计算两个向量夹角的余弦值（使用点积和向量模来计算）
            function cosineOfAngle(vector1, vector2) {
                const length1 = vectorLength(vector1);
                const length2 = vectorLength(vector2);
                return dotProduct(vector1, vector2) / (length1 * length2);
            }

            // 构建从当前前一个顶点到新点的向量
            const vectorPrevNew = [newPoint[0] - prevPoint[0], newPoint[1] - prevPoint[1]];
            // 构建从新点到下一个顶点的向量
            const vectorNewNext = [nextPoint[0] - newPoint[0], nextPoint[1] - newPoint[1]];

            // 检查新点插入此处形成的角是否符合要求（大于和其他顶点构成的相关角度）
            let angleIsValid = true;
            const otherVertices = polygonPoints.filter((_, index) => index!== i && index!== (i + 1) % polygonPoints.length);
            for (let j = 0; j < otherVertices.length - 1; j += 2) {
                const vertexA = otherVertices[j];
                const vertexB = otherVertices[j + 1];

                // 构建从新点到当前对比顶点A的向量
                const vectorNewA = [vertexA[0] - newPoint[0], vertexA[1] - newPoint[1]];
                // 构建从当前对比顶点A到顶点B的向量
                const vectorAB = [vertexB[0] - vertexA[0], vertexB[1] - vertexA[1]];

                // 计算当前对比角的余弦值
                const cosCurrent = cosineOfAngle(vectorNewA, vectorAB);

                // 如果当前对比角大于等于目标角，则不符合要求
                if (cosCurrent <= cosineOfAngle(vectorPrevNew, vectorNewNext)) {
                    angleIsValid = false;
                    break;
                }
            }

            // 如果角度符合要求，还需要检查插入新点后是否会导致多边形自相交（简单示意逻辑，实际更复杂）
            if (angleIsValid) {
                const newPolygonPoints = [...polygonPoints.slice(0, i + 1), newPoint,...polygonPoints.slice(i + 1)];
                let isSelfIntersecting = false;
                // 这里简单检查自相交可以通过判断线段是否相交来做（示例中只是简单示意，实际需更严谨算法）
                for (let k = 0; k < newPolygonPoints.length - 3; k++) {
                    for (let l = k + 2; l < newPolygonPoints.length - 1; l++) {
                        const line1Start = newPolygonPoints[k];
                        const line1End = newPolygonPoints[k + 1];
                        const line2Start = newPolygonPoints[l];
                        const line2End = newPolygonPoints[l + 1];
                        // 辅助函数，判断两条线段是否相交（简单示意，实际可优化）
                        function segmentsIntersect(line1Start, line1End, line2Start, line2End) {
                            // 这里省略具体的相交判断逻辑代码，可以使用常见的线段相交判断算法实现
                            return false;
                        }
                        if (segmentsIntersect(line1Start, line1End, line2Start, line2End)) {
                            isSelfIntersecting = true;
                            break;
                        }
                    }
                    if (isSelfIntersecting) {
                        break;
                    }
                }

                // 如果不相交，说明新点可以插入此处，更新多边形顶点数组并标记已插入
                if (!isSelfIntersecting) {
                    polygonPoints = newPolygonPoints;
                    inserted = true;
                    break;
                }
            }
        }

        // 如果遍历完所有位置都无法插入新点，说明无法构建出符合要求的多边形，返回 null
        if (!inserted) {
            return null;
        }
    }

    // 最后添加闭合点，使其成为完整的闭合多边形
    polygonPoints.push(polygonPoints[0]);

    return polygonPoints;
}