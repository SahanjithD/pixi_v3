"""Simple MJPEG HTTP preview server for BGR frames.

Usage pattern (from a runner):

    from pixi.utils.preview_server import start_preview_server

    preview_output, httpd, thread = start_preview_server(port=8000)

    # In your main loop, whenever you have a BGR frame:
    preview_output.update(frame)

    # On shutdown:
    httpd.shutdown()
    thread.join(timeout=1.0)
"""

from __future__ import annotations

from http import server
from threading import Condition
import threading
from typing import Optional, Tuple

import cv2


PAGE = """
<html>
<head>
  <title>Pixi Camera Preview</title>
</head>
<body>
  <h1>Pixi Camera Preview</h1>
  <img src="/stream.mjpg" width="100%" />
</body>
</html>
"""


class PreviewOutput:
    """Holds the latest JPEG frame for HTTP streaming."""

    def __init__(self, quality: int = 60, scale: float = 0.5) -> None:
        self.frame: Optional[bytes] = None
        self.condition = Condition()
        self.quality = quality
        self.scale = scale
        self._encoding = False

    def update(self, bgr_frame) -> None:
        """Update the current frame from a BGR image.

        This method is non-blocking under load; if an encoding is already
        in progress, the new frame is skipped to avoid slowing the main loop.
        """

        if self._encoding:
            return
        self._encoding = True
        try:
            frame = bgr_frame
            if self.scale != 1.0:
                h, w = frame.shape[:2]
                frame = cv2.resize(frame, (int(w * self.scale), int(h * self.scale)))

            ok, buf = cv2.imencode(
                ".jpg",
                frame,
                [cv2.IMWRITE_JPEG_QUALITY, self.quality],
            )
            if not ok:
                return
            data = buf.tobytes()
            with self.condition:
                self.frame = data
                self.condition.notify_all()
        finally:
            self._encoding = False


class _PreviewHandler(server.BaseHTTPRequestHandler):
    output: PreviewOutput | None = None

    def do_GET(self) -> None:  # noqa: N802 - required name
        output = self.output
        if output is None:
            self.send_error(503, "Preview not ready")
            return

        if self.path == "/":
            content = PAGE.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", len(content))
            self.end_headers()
            self.wfile.write(content)
            return

        if self.path == "/stream.mjpg":
            self.send_response(200)
            self.send_header("Age", 0)
            self.send_header("Cache-Control", "no-cache, private")
            self.send_header("Pragma", "no-cache")
            self.send_header(
                "Content-Type",
                "multipart/x-mixed-replace; boundary=FRAME",
            )
            self.end_headers()
            try:
                while True:
                    with output.condition:
                        output.condition.wait()
                        frame = output.frame
                    if frame is None:
                        continue
                    self.wfile.write(b"--FRAME\r\n")
                    self.wfile.write(b"Content-Type: image/jpeg\r\n")
                    self.wfile.write(
                        b"Content-Length: %d\r\n\r\n" % len(frame)
                    )
                    self.wfile.write(frame)
                    self.wfile.write(b"\r\n")
            except Exception:
                # Client disconnected or server shutting down.
                pass
            return

        self.send_error(404)
        self.end_headers()


class _PreviewServer(server.HTTPServer):
    allow_reuse_address = True


def start_preview_server(
    port: int = 8000,
    *,
    quality: int = 60,
    scale: float = 0.5,
) -> Tuple[PreviewOutput, _PreviewServer, threading.Thread]:
    """Start an MJPEG HTTP server on the given port.

    Returns ``(output, httpd, thread)`` where ``output.update(frame)`` should be
    called with BGR frames from OpenCV.
    """

    output = PreviewOutput(quality=quality, scale=scale)
    _PreviewHandler.output = output
    httpd = _PreviewServer(("0.0.0.0", port), _PreviewHandler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    print(
        f"[Preview] Serving camera on http://0.0.0.0:{port} "
        f"(quality={quality}, scale={scale})"
    )
    return output, httpd, thread
