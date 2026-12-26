"""Local photo and video detector with the inspection platform."""
import argparse
from io import BytesIO
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import logging
import os
import re
import select
import shutil
import socket
from tempfile import TemporaryDirectory
from pathlib import Path
import sys
from threading import Lock
from time import perf_counter
from urllib.parse import parse_qs, urlsplit

from inspection_video import analyse, convert, MAX_VIDEO_BYTES

ROOT = Path(__file__).resolve().parents[1]
FRONT = ROOT / "pilot-cloud-master-v2"
DIST = FRONT / "inspection-dist"
YOLO_ROOT = ROOT / "yolov12-main_feiyuanma" / "yolov12-main_feiyuanma" / "yolov12-main"
EXPERIMENT = "exp20"
WEIGHTS = YOLO_ROOT / "runs" / "train" / EXPERIMENT / "weights" / "best.pt"
MODEL = "YOLOv12 · " + EXPERIMENT
MAX_BYTES = 32 * 1024 * 1024
MAX_PIXELS = 50_000_000
PORT = 8092
ORIGINS = {"null"} | {f"http://{host}:{port}" for host in ("localhost", "127.0.0.1")
                      for port in (8086, 8092, 8093)}
sys.path.insert(0, str(YOLO_ROOT))
os.environ.update(YOLO_CONFIG_DIR=str(FRONT / ".artifacts" / "inspection-yolo-config"),
                  YOLO_AUTOINSTALL="false", YOLO_OFFLINE="true")
from PIL import Image, ImageOps, UnidentifiedImageError


class Detector:
    def __init__(self):
        if not WEIGHTS.is_file():
            raise FileNotFoundError(WEIGHTS)
        import ultralytics
        import torch
        if Path(ultralytics.__file__).resolve().parent != YOLO_ROOT / "ultralytics":
            raise RuntimeError("Unexpected ultralytics module")
        torch.set_num_threads(min(6, os.cpu_count() or 1))
        self.model = ultralytics.YOLO(str(WEIGHTS))
        if self.model.names != {0: "building"}:
            raise RuntimeError("Expected a building-only checkpoint")
        self.lock = Lock()
        self.video_lock = Lock()
        # Ultralytics reuses the predictor initialized during warm-up.
        self.device = 0 if torch.cuda.is_available() else "cpu"

    def detect(self, raw, confidence):
        with self.lock:
            try:
                with Image.open(BytesIO(raw), formats=("JPEG", "PNG", "WEBP")) as photo:
                    if photo.width * photo.height > MAX_PIXELS or getattr(photo, "is_animated", False):
                        raise ValueError("请使用不超过 5000 万像素的静态照片")
                    image = ImageOps.exif_transpose(photo).convert("RGB")
            except (Image.DecompressionBombError, UnidentifiedImageError, SyntaxError, OSError) as exc:
                raise ValueError("照片损坏或格式不支持，请使用 JPG、PNG 或 WebP") from exc
            start = perf_counter()
            result = self.model.predict(source=image, imgsz=640, conf=confidence, device=self.device,
                                        verbose=False, save=False, max_det=300)[0]
            findings = []
            for x1, y1, x2, y2, score, cls in result.boxes.data.tolist():
                if int(cls) != 0 or x2 <= x1 or y2 <= y1:
                    continue
                findings.append(dict(label="building", confidence=round(score, 5),
                                     x=x1/image.width, y=y1/image.height,
                                     width=(x2-x1)/image.width, height=(y2-y1)/image.height))
            return dict(model=MODEL, threshold=confidence, width=image.width, height=image.height,
                        elapsedMs=round((perf_counter()-start)*1000), findings=findings)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(DIST), **kwargs)

    def end_headers(self):
        origin = self.headers.get("Origin")
        if origin in ORIGINS:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Inspection-Confidence")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def respond(self, code, data):
        raw = json.dumps(data, ensure_ascii=False, allow_nan=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def list_directory(self, path):
        self.send_error(404)

    def serve_clip(self, head=False):
        # A browser may request only the metadata or seek into the middle of the MP4.
        clip = DIST / "inspection-media" / "rooftops.mp4"
        if not clip.is_file():
            return self.send_error(404)
        total = clip.stat().st_size
        start, end = 0, total-1
        partial = re.fullmatch(r"bytes=(\d{0,18})-(\d{0,18})", self.headers.get("Range", ""))
        if partial and any(partial.groups()):
            first, last = partial.groups()
            if first:
                start = int(first)
                if last:
                    end = min(end, int(last))
            else:
                start = max(0, total - int(last))
            if start > end:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{total}")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            self.send_response(206)
            self.send_header("Content-Range", f"bytes {start}-{end}/{total}")
        else:
            self.send_response(200)
        remaining = end-start+1
        self.send_header("Content-Length", str(remaining))
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.end_headers()
        if head:
            return
        try:
            with clip.open("rb") as stream:
                stream.seek(start)
                while remaining:
                    chunk = stream.read(min(remaining, 256*1024))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    remaining -= len(chunk)
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            pass  # Normal when the player seeks or exits.

    def do_HEAD(self):
        if urlsplit(self.path).path == "/inspection-media/rooftops.mp4":
            return self.serve_clip(head=True)
        super().do_HEAD()

    def do_GET(self):
        if urlsplit(self.path).path == "/inspection-media/rooftops.mp4":
            return self.serve_clip()
        if urlsplit(self.path).path == "/inspection/health":
            self.respond(200, dict(model=MODEL, classes=["building"], video=True,
                                   device="cuda" if self.server.detector.device == 0 else "cpu"))
        else:
            super().do_GET()

    def do_OPTIONS(self):
        self.send_response(204 if self.headers.get("Origin") in ORIGINS else 403)
        self.end_headers()

    def handle_video(self, transcode):
        if self.headers.get("Origin") not in (ORIGINS - {"null"}) | {None}:
            return self.respond(403, {"error": "仅允许本机检测页面"})
        if self.headers.get_content_type() != "application/octet-stream":
            return self.respond(415, {"error": "请上传视频文件"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            params = parse_qs(urlsplit(self.path).query)
            fps = int(params.get("fps", ["10"])[0])
            threshold = float(params.get("confidence", ["0.4"])[0])
        except ValueError:
            return self.respond(400, {"error": "视频参数无效"})
        if not 0 < size <= MAX_VIDEO_BYTES:
            return self.respond(413, {"error": "视频不能为空或超过 8 GB"})
        if fps not in (5, 10, 30) or not .2 <= threshold <= .9:
            return self.respond(400, {"error": "采样频率或置信度超出范围"})
        detector = self.server.detector
        if not detector.video_lock.acquire(blocking=False):
            return self.respond(409, {"error": "已有视频正在处理，请稍后再试"})
        self.connection.settimeout(120)
        streamed = False

        def send(event):
            self.wfile.write((json.dumps(event, ensure_ascii=False, allow_nan=False,
                                         separators=(",", ":")) + "\n").encode())
            self.wfile.flush()

        def disconnected():
            readable = select.select([self.connection], [], [], 0)[0]
            return bool(readable and not self.connection.recv(1, socket.MSG_PEEK))

        try:
            # Never serve uploaded files from the static root or use a client-provided path.
            with TemporaryDirectory(prefix="video-", dir=FRONT / ".artifacts") as folder:
                path = Path(folder) / "source"
                with path.open("wb") as stream:
                    while size:
                        buf = self.rfile.read(min(size, 1024*1024))
                        if not buf:
                            raise ConnectionAbortedError()
                        stream.write(buf)
                        size -= len(buf)
                if transcode:
                    output = Path(folder) / "preview.mp4"
                    convert(path, output, disconnected)
                    self.send_response(200)
                    self.send_header("Content-Type", "video/mp4")
                    self.send_header("Content-Length", str(output.stat().st_size))
                    self.end_headers()
                    with output.open("rb") as source:
                        shutil.copyfileobj(source, self.wfile, length=256*1024)
                    return
                self.send_response(200)
                self.send_header("Content-Type", "application/x-ndjson; charset=utf-8")
                self.send_header("Connection", "close")
                self.end_headers()
                streamed = True
                result = analyse(detector, path, fps, threshold, send)
                send(dict(type="result", model=MODEL, **result))
        except (ConnectionError, TimeoutError):
            pass  # Closing the page or cancelling aborts inference at the next progress write.
        except Exception as exc:
            if not isinstance(exc, ValueError):
                logging.exception("Video processing failed")
            message = str(exc) if isinstance(exc, ValueError) else "视频处理失败，请检查本地检测服务窗口"
            if streamed:
                send(dict(type="error", error=message))
            else:
                self.respond(422, {"error": message})
        finally:
            detector.video_lock.release()

    def do_POST(self):
        path = urlsplit(self.path).path
        if path in ("/inspection/video", "/inspection/video/convert"):
            return self.handle_video(path.endswith("/convert"))
        if self.path != "/inspection/detect":
            return self.respond(404, {"error": "未知接口"})
        if self.headers.get("Origin") not in ORIGINS | {None}:
            return self.respond(403, {"error": "仅允许本机演示页面"})
        if self.headers.get_content_type() not in ("image/jpeg", "image/png", "image/webp"):
            return self.respond(415, {"error": "仅支持 JPG、PNG、WebP 照片"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            threshold = float(self.headers.get("X-Inspection-Confidence", "0.4"))
        except ValueError:
            return self.respond(400, {"error": "文件大小或置信度无效"})
        if not 0 < size <= MAX_BYTES:
            return self.respond(413, {"error": "照片需小于等于 32 MB 且不能为空"})
        if not 0.05 <= threshold <= 0.99:
            return self.respond(400, {"error": "置信度须在 5% 至 99% 之间"})
        self.connection.settimeout(30)
        try:
            data = self.server.detector.detect(self.rfile.read(size), threshold)
        except ValueError as exc:
            return self.respond(422, {"error": str(exc)})
        except Exception:
            logging.exception("Photo detection failed")
            return self.respond(500, {"error": "模型推理失败，请检查检测服务窗口"})
        self.respond(200, data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--example", action="store_true", help="Refresh the bundled offline sample")
    parser.add_argument("--open", action="store_true", help="Open the demo once the model is ready")
    parser.add_argument("--video", action="store_true", help="Open direct video inspection")
    args = parser.parse_args()
    (FRONT / ".artifacts").mkdir(exist_ok=True)
    detector = Detector()
    demo = FRONT / "inspection-demo"
    prediction = detector.detect((demo / "district.png").read_bytes(), 0.4)
    if args.example:
        prediction.pop("elapsedMs")
        print(prediction)
        (demo / "sample-prediction.json").write_text(
            json.dumps(prediction, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return
    with ThreadingHTTPServer(("127.0.0.1", PORT), Handler) as server:
        server.detector = detector
        page = "video-inspection" if args.video else "inspection-demo"
        url = f"http://127.0.0.1:{PORT}/#/planeRoute/{page}"
        print(f"{MODEL} ready at {url}", flush=True)
        if args.open:
            import webbrowser
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
