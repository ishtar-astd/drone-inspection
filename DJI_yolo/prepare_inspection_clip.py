"""Prepare the time-aligned replay with the live video detector's settings."""
import json

from inspection_server import Detector, FRONT, MODEL
from inspection_video import analyse, overlap, tracks_for

CLIP = FRONT / "public/inspection-media/rooftops.mp4"
OUTPUT = FRONT / "src/views/planeRoute/inspection-video.json"
SOURCE = "DJI_0722.MP4"
IN_SECONDS = 10
OUT_SECONDS = 35
FPS = 30


def main():
    detector = Detector()
    result = analyse(detector, CLIP, FPS, .40, lambda event: None)
    if result["frames"] != (OUT_SECONDS - IN_SECONDS) * FPS:
        raise RuntimeError("Unexpected duration for the bundled clip")
    result.pop("elapsedMs")
    result.update(model=MODEL, source=SOURCE, inSec=IN_SECONDS, outSec=OUT_SECONDS)
    OUTPUT.write_text(json.dumps(result, separators=(",", ":"), ensure_ascii=False)+"\n", encoding="utf-8")
    for t in result["tracks"]:
        print(t["start"], t["end"], t["peak"], t["bestFrame"])


if __name__ == "__main__":
    main()
