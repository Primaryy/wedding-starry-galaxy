#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
星河婚礼纪 3D 交互网站 — 本地运行与多媒体上传持久化服务
支持：
  - GET  /api/data       读取当前保存的新人配置、照片列表与音乐信息
  - POST /api/data       保存新人配置与照片文案数据到 data/wedding_data.json
  - POST /api/upload     上传照片或音频文件 (JSON base64 dataURL)，落盘保存到 uploads/ 目录并返回静态路径
"""

import os
import json
import time
import uuid
import base64
import mimetypes
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOAD_PHOTO_DIR = os.path.join(BASE_DIR, "uploads", "photos")
UPLOAD_MUSIC_DIR = os.path.join(BASE_DIR, "uploads", "music")
DATA_FILE = os.path.join(DATA_DIR, "wedding_data.json")

for d in (DATA_DIR, UPLOAD_PHOTO_DIR, UPLOAD_MUSIC_DIR):
    os.makedirs(d, exist_ok=True)


class WeddingRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        if self.path.startswith("/api/") or self.path.endswith(".html"):
            self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/data":
            if os.path.exists(DATA_FILE):
                try:
                    with open(DATA_FILE, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    return self._send_json({"ok": True, "hasSaved": True, "data": data})
                except Exception as e:
                    return self._send_json({"ok": False, "error": str(e)}, 500)
            return self._send_json({"ok": True, "hasSaved": False, "data": None})
        return super().do_GET()

    def do_POST(self):
        parsed = urlparse(self.path)
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length > 0 else b"{}"

        if parsed.path == "/api/data":
            try:
                payload = json.loads(raw.decode("utf-8"))
                with open(DATA_FILE, "w", encoding="utf-8") as f:
                    json.dump(payload, f, ensure_ascii=False, indent=2)
                return self._send_json({"ok": True})
            except Exception as e:
                return self._send_json({"ok": False, "error": str(e)}, 500)

        if parsed.path == "/api/upload":
            try:
                payload = json.loads(raw.decode("utf-8"))
                kind = payload.get("kind", "photo")  # 'photo' | 'music'
                filename = payload.get("filename", "")
                data_url = payload.get("dataUrl", "")
                if not data_url or "," not in data_url:
                    return self._send_json({"ok": False, "error": "Invalid dataUrl"}, 400)

                header, b64 = data_url.split(",", 1)
                binary = base64.b64decode(b64)

                ext = os.path.splitext(filename)[1].lower()
                if not ext:
                    if "audio/mpeg" in header:
                        ext = ".mp3"
                    elif "audio/mp4" in header or "audio/x-m4a" in header:
                        ext = ".m4a"
                    elif "audio/wav" in header:
                        ext = ".wav"
                    elif "audio/ogg" in header:
                        ext = ".ogg"
                    elif "image/png" in header:
                        ext = ".png"
                    elif "image/webp" in header:
                        ext = ".webp"
                    else:
                        ext = ".jpg"

                uid = f"{int(time.time())}_{uuid.uuid4().hex[:8]}{ext}"
                target_dir = UPLOAD_MUSIC_DIR if kind == "music" else UPLOAD_PHOTO_DIR
                sub_path = f"uploads/{'music' if kind == 'music' else 'photos'}/{uid}"
                full_path = os.path.join(target_dir, uid)

                with open(full_path, "wb") as f:
                    f.write(binary)

                return self._send_json({
                    "ok": True,
                    "url": sub_path,
                    "filename": filename or uid,
                    "size": len(binary)
                })
            except Exception as e:
                return self._send_json({"ok": False, "error": str(e)}, 500)

        return self._send_json({"ok": False, "error": "Not found"}, 404)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8899"))
    server = ThreadingHTTPServer(("0.0.0.0", port), WeddingRequestHandler)
    print("==========================================================")
    print(f"✨ [星河婚礼纪 3D 交互纪念网站] 服务已启动！")
    print(f"👉 创作与预览地址: http://localhost:{port}")
    print(f"🎁 纯净礼宾预览版: http://localhost:{port}/?gift=1")
    print("==========================================================")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止。")
