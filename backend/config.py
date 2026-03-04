"""配置管理 — 所有可配置参数集中在此。"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── 路径 ──
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "backend" / "data"

# ── AI API ──
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")

# 默认使用的视觉模型: "openai" 或 "anthropic"
VISION_PROVIDER = os.getenv("VISION_PROVIDER", "openai")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")
ANTHROPIC_MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")

# ── 屏幕捕获 ──
# 截图间隔（秒）。关键回合可动态降低
CAPTURE_INTERVAL = float(os.getenv("CAPTURE_INTERVAL", "2.0"))
CAPTURE_INTERVAL_FAST = float(os.getenv("CAPTURE_INTERVAL_FAST", "0.5"))

# 截图质量（JPEG 质量 0-100，用于压缩传给 API）
CAPTURE_QUALITY = int(os.getenv("CAPTURE_QUALITY", "60"))

# 指定显示器编号（0 = 全部，1 = 主显示器）
CAPTURE_MONITOR = int(os.getenv("CAPTURE_MONITOR", "1"))

# ── WebSocket ──
WS_HOST = os.getenv("WS_HOST", "127.0.0.1")
WS_PORT = int(os.getenv("WS_PORT", "8765"))

# ── 帧差检测 ──
# 两帧之间像素差异低于此阈值则跳过分析（0-1）
FRAME_DIFF_THRESHOLD = float(os.getenv("FRAME_DIFF_THRESHOLD", "0.02"))
