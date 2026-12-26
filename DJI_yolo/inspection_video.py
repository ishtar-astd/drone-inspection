"""Local video decoding, multi-scale building detection and time-aligned tracks."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
from statistics import mean, median
import subprocess
from time import perf_counter

import numpy as np

SCALES = (256, 288, 448, 512, 640, 1280)
MAX_VIDEO_BYTES = 8 * 1024 ** 3
MAX_SECONDS = 30 * 60
# Use the configured FFmpeg distribution, PATH or the existing workstation installation.
FFMPEG = Path(os.getenv("INSPECTION_FFMPEG") or shutil.which("ffmpeg") or
              "E:/anaconda3/envs/GPTSoVits/Library/bin/ffmpeg.exe")
PROBE = FFMPEG.with_name("ffprobe" + FFMPEG.suffix)
INPUT = ["-v", "error", "-protocol_whitelist", "file", "-format_whitelist", "mov,matroska,webm,avi"]

def overlap(a, b):
    width = max(0, min(a[2], b[2]) - max(a[0], b[0]))
    height = max(0, min(a[3], b[3]) - max(a[1], b[1]))
    union = sum((p[2]-p[0]) * (p[3]-p[1]) for p in (a, b)) - width * height
    return width * height / union if union > 0 else 0


def tracks_for(frames, fps, threshold=.40):
    max_gap = max(1, round(fps * 4 / 30))
    radius = max(1, round(fps * 2 / 30))
    # Keep only recent tracks in the matching loop for long recordings.
    tracks, recent = [], []
    for frame, candidates in enumerate(frames):
        recent = [t for t in recent if frame - t[-1][0] <= max_gap + 1]
        active = recent.copy()
        for box in sorted(candidates, key=lambda b: -b[4]):
            if box[4] < min(.25, threshold):
                continue
            best = max(active, key=lambda t: overlap(t[-1][1], box), default=None)
            if best and overlap(best[-1][1], box) >= .25:
                best.append((frame, box))
                active.remove(best)
            elif all(overlap(t[-1][1], box) < .45 for t in recent if t[-1][0] == frame):
                tracks.append([(frame, box)])
                recent.append(tracks[-1])

    # Exclude brief, low-confidence detections. Smooth geometry only, keeping
    # confidence from the original detector. Very small roof details are too
    # ambiguous to present at playback size (less than 0.2% of the frame).
    result = []
    for track in tracks:
        scores = [b[4] for _, b in track]
        area = median((b[2]-b[0]) * (b[3]-b[1]) for _, b in track)
        if len(track) < min(fps, len(frames)) or mean(scores) < threshold or area < .002:
            continue
        boxes = {}
        for i, (frame, box) in enumerate(track):
            local = track[max(0, i-radius):i+radius+1]
            x1, y1, x2, y2 = [median(b[index] for _, b in local) for index in range(4)]
            bounds = [round(v, 5) for v in (x1, y1, x2-x1, y2-y1)]
            if i:
                prev = track[i-1][0]
                # Bridge short gaps (up to four frames at 30 fps), without inventing detector scores.
                for gap in range(prev+1, frame):
                    ratio = (gap-prev)/(frame-prev)
                    boxes[str(gap)] = [round(a+(b-a)*ratio, 5) for a,b in zip(boxes[str(prev)], bounds)] + [None]
            boxes[str(frame)] = bounds + [round(box[4], 5)]
        result.append(dict(start=track[0][0], end=track[-1][0], peak=round(max(scores),4),
                           bestFrame=track[scores.index(max(scores))][0], boxes=boxes))
    return sorted(result, key=lambda t: (t["start"], -t["peak"]))

def distinct(box, other):
    # Discard a second scale's detection of the same roof, including nested boxes.
    common = max(0, min(box[2], other[2]) - max(box[0], other[0])) * (
        max(0, min(box[3], other[3]) - max(box[1], other[1])))
    small = min((b[2]-b[0]) * (b[3]-b[1]) for b in (box, other))
    return overlap(box, other) < .35 and common < .70 * small


def detect_batch(detector, images, threshold):
    candidates = [[] for _ in images]
    for scale in SCALES:
        with detector.lock:
            predictions = detector.model.predict(images, imgsz=scale, device=detector.device,
                conf=min(.2, threshold), max_det=20, verbose=False, save=False)
            for row, prediction in zip(candidates, predictions):
                boxes = prediction.boxes
                row.extend(xy + [v] for xy, v in zip(boxes.xyxyn.tolist(), boxes.conf.tolist()))
    for row in candidates:
        kept = []
        for box in sorted(row, key=lambda b: -b[4]):
            if box[4] >= min(.25, threshold) and all(distinct(box, b) for b in kept):
                kept.append(box)
        yield kept


def probe(path):
    if not FFMPEG.is_file() or not PROBE.is_file():
        raise ValueError("缺少 FFmpeg 或 ffprobe，请配置 INSPECTION_FFMPEG 后重启服务")
    cmd = [str(PROBE), *INPUT, "-select_streams", "v:0", "-show_entries",
           "format=duration:stream=duration,width,height:stream_side_data=rotation", "-of", "json", str(path)]
    try:
        data = json.loads(subprocess.check_output(cmd, stderr=subprocess.DEVNULL, timeout=30))
        stream = data["streams"][0]
        width, height = int(stream["width"]), int(stream["height"])
        duration = float(stream.get("duration") or data["format"]["duration"])
        if any(int(s.get("rotation", 0)) % 180 == 90 for s in stream.get("side_data_list", [])):
            width, height = height, width
    except (subprocess.SubprocessError, ValueError, KeyError, IndexError, TypeError) as exc:
        raise ValueError("无法读取视频，请检查文件是否完整，或使用 MP4、MOV、WebM、AVI 视频") from exc
    if not 0 < duration <= MAX_SECONDS:
        raise ValueError("请导入时长不超过 30 分钟的视频")
    if min(width, height) < 2 or max(width, height) > 8192 or width*height > 8192*4320:
        raise ValueError("视频尺寸无效或超过 8K")
    scale = min(1, 1920 / max(width, height))
    return duration, max(2, round(width*scale/2)*2), max(2, round(height*scale/2)*2)


def decode_args(path):
    return [str(FFMPEG), "-nostdin", *INPUT, "-threads", "4", "-i", str(path),
            "-map", "0:v:0", "-an", "-sn", "-dn", "-t", str(MAX_SECONDS)]


def convert(path, output, disconnected):
    _, w, h = probe(path)
    # Only needed when the browser lacks a decoder for the original recording.
    command = [*decode_args(path), "-vf", f"fps=30,scale={w}:{h}", "-pix_fmt", "yuv420p",
               "-c:v", "libopenh264", "-b:v", "9M", "-g", "30", "-movflags", "+faststart", str(output)]
    deadline = perf_counter() + 3600
    with subprocess.Popen(command, stderr=subprocess.DEVNULL) as proc:
        try:
            while proc.poll() is None:
                try:
                    proc.wait(timeout=.5)
                except subprocess.TimeoutExpired:
                    if disconnected():
                        raise ConnectionAbortedError()
                    if perf_counter() > deadline:
                        raise ValueError("转码超时，请缩短片段后再试")
            if proc.returncode:
                raise ValueError("转码失败，请确认 FFmpeg 支持 libopenh264，或导入 H.264 编码的 MP4")
        finally:
            if proc.poll() is None:
                proc.kill()


@contextmanager
def decoder(path, fps, width, height):
    # Sample by presentation timestamp, including variable-frame-rate recordings.
    cmd = [*decode_args(path), "-vf", f"fps={fps},scale={width}:{height}:flags=lanczos",
           "-pix_fmt", "bgr24", "-f", "rawvideo", "pipe:1"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        try:
            yield proc.stdout
            if proc.wait():
                raise ValueError("视频解码失败，请检查源文件")
        finally:
            if proc.poll() is None:
                proc.kill()


def analyse(detector, path, fps, threshold, send):
    start = perf_counter()
    duration, width, height = probe(path)
    total = max(1, round(duration * fps))
    frames = []
    frame_size = width * height * 3
    send(dict(type="progress", frames=0, total=total))
    with decoder(path, fps, width, height) as pipe:
        while True:
            batch = []
            for _ in range(8 if detector.device == 0 else 4):
                raw = pipe.read(frame_size)
                if not raw:
                    break
                if len(raw) != frame_size:
                    raise ValueError("视频帧不完整")
                batch.append(np.frombuffer(raw, np.uint8).reshape(height, width, 3))
            if not batch:
                break
            frames.extend(detect_batch(detector, batch, threshold))
            send(dict(type="progress", frames=len(frames), total=total))
    if not frames or len(frames) < total - max(2, fps):
        raise ValueError("视频过短或解码不完整，请检查原片后重试")
    tracks = tracks_for(frames, fps, threshold)
    return dict(fps=fps, frames=len(frames), tracks=tracks, threshold=threshold, scales=SCALES,
                elapsedMs=round((perf_counter()-start)*1000))
