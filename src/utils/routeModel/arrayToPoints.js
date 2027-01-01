export function convertToArrayOfWaypoints(arrayOfCoordinates) {
    return arrayOfCoordinates.map((coordinate, index) => {
        return {
            coordinates: coordinate,
            index: index
        };
    });
}
