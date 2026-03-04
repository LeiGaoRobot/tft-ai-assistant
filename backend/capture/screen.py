"""屏幕捕获模块 — 基于 mss 实现高性能截屏。"""

import io
import time
import base64
from typing import Optional

import mss
import mss.tools
from PIL import Image

from config import CAPTURE_MONITOR, CAPTURE_QUALITY


class ScreenCapture:
    """管理截屏生命周期，支持全屏/区域截图。"""

    def __init__(self, monitor: int = CAPTURE_MONITOR):
        self._sct = mss.mss()
        self._monitor = monitor
        self._last_capture_time: float = 0

    # ── 公共接口 ──

    def grab(self, region: Optional[dict] = None) -> Image.Image:
        """
        截取屏幕画面。

        Args:
            region: 可选的截取区域 {"left": x, "top": y, "width": w, "height": h}。
                    省略则截取指定显示器的全屏画面。

        Returns:
            PIL Image 对象。
        """
        monitor = region or self._sct.monitors[self._monitor]
        raw = self._sct.grab(monitor)
        img = Image.frombytes("RGB", raw.size, raw.bgra, "raw", "BGRX")
        self._last_capture_time = time.time()
        return img

    def grab_as_base64(self, region: Optional[dict] = None, max_size: int = 1024) -> str:
        """
        截图并返回压缩后的 base64 字符串，可直接传给 AI API。

        Args:
            region: 截取区域。
            max_size: 长边最大像素数（缩小图像以降低 API 成本）。

        Returns:
            JPEG base64 编码字符串。
        """
        img = self.grab(region)
        img = self._resize(img, max_size)
        return self._to_base64(img)

    @property
    def last_capture_time(self) -> float:
        return self._last_capture_time

    # ── 内部方法 ──

    @staticmethod
    def _resize(img: Image.Image, max_size: int) -> Image.Image:
        """等比例缩放，长边不超过 max_size。"""
        w, h = img.size
        if max(w, h) <= max_size:
            return img
        ratio = max_size / max(w, h)
        return img.resize((int(w * ratio), int(h * ratio)), Image.LANCZOS)

    @staticmethod
    def _to_base64(img: Image.Image) -> str:
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=CAPTURE_QUALITY)
        return base64.b64encode(buf.getvalue()).decode("utf-8")

    def close(self):
        self._sct.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()
