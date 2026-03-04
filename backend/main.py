"""FastAPI 后端主入口 — 屏幕捕获 → AI 分析 → 策略建议 → WebSocket 推送。"""

from __future__ import annotations

import asyncio
import logging
import time
from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

import config
from capture.screen import ScreenCapture
from capture.preprocessor import FrameDiffDetector
from vision.analyzer import VisionAnalyzer
from game.tracker import StateTracker
from strategy.engine import StrategyEngine

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ── 全局单例 ──────────────────────────────────────────────────────────────────
capture = ScreenCapture(monitor=config.CAPTURE_MONITOR)
diff_detector = FrameDiffDetector(threshold=config.FRAME_DIFF_THRESHOLD)
analyzer = VisionAnalyzer()
tracker = StateTracker()
engine = StrategyEngine()

# 连接的 WebSocket 客户端集合
_clients: set[WebSocket] = set()

# 后台任务停止信号
_stop_event = asyncio.Event()


# ── 后台主循环 ─────────────────────────────────────────────────────────────────
async def _analysis_loop() -> None:
    """定时截图 → 分析 → 推送建议给所有前端客户端。"""
    logger.info("分析循环已启动，截图间隔 %.1fs", config.CAPTURE_INTERVAL)
    last_push_time = 0.0

    while not _stop_event.is_set():
        loop_start = time.monotonic()

        try:
            # 1. 截图
            image = capture.grab()

            # 2. 帧差检测：相似帧跳过
            if diff_detector.is_similar(image):
                logger.debug("帧差低，跳过本次分析")
            else:
                # 3. AI 分析（在线程池中运行，避免阻塞事件循环）
                state = await asyncio.get_event_loop().run_in_executor(
                    None, analyzer.analyze, image
                )

                # 4. 状态更新
                merged = tracker.update(state)

                # 5. 生成建议
                if merged:
                    result = engine.advise(merged)
                    result["game_state"] = _state_to_dict(merged)

                    # 6. 推送给所有连接的客户端
                    await _broadcast(result)
                    last_push_time = time.monotonic()

        except Exception as exc:
            logger.error("分析循环异常: %s", exc, exc_info=True)

        # 动态调节截图间隔：备战/选秀期加速
        current_state = tracker.current
        if current_state and current_state.phase.value in ("planning", "carousel"):
            interval = config.CAPTURE_INTERVAL_FAST
        else:
            interval = config.CAPTURE_INTERVAL

        elapsed = time.monotonic() - loop_start
        sleep_time = max(0.1, interval - elapsed)
        await asyncio.sleep(sleep_time)


async def _broadcast(data: dict) -> None:
    """向所有已连接的 WebSocket 客户端广播数据。"""
    if not _clients:
        return

    import json
    payload = json.dumps(data, ensure_ascii=False)
    disconnected = set()

    for ws in list(_clients):
        try:
            await ws.send_text(payload)
        except Exception:
            disconnected.add(ws)

    _clients.difference_update(disconnected)


def _state_to_dict(state) -> dict:
    """将 GameState 转为可 JSON 序列化的字典。"""
    return {
        "phase": state.phase.value,
        "stage": state.stage,
        "player": {
            "level": state.player.level,
            "gold": state.player.gold,
            "hp": state.player.hp,
            "streak": state.player.streak,
            "xp": state.player.xp,
        },
        "board": [
            {
                "name": c.name,
                "star": c.star,
                "items": c.items,
                "position": list(c.position) if c.position else None,
            }
            for c in state.board
        ],
        "bench": [
            {"name": c.name, "star": c.star, "items": c.items}
            for c in state.bench
        ],
        "shop": [
            {"name": c.name, "cost": c.cost}
            for c in state.shop
        ],
        "traits": state.traits,
    }


# ── FastAPI 生命周期 ────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(_analysis_loop())
    logger.info("后端服务已启动")
    yield
    _stop_event.set()
    task.cancel()
    logger.info("后端服务已关闭")


app = FastAPI(title="TFT AI Assistant", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── HTTP 端点 ──────────────────────────────────────────────────────────────────
@app.get("/health")
async def health():
    """健康检查。"""
    return {
        "status": "ok",
        "clients": len(_clients),
        "has_state": tracker.current is not None,
    }


@app.post("/demo")
async def inject_demo():
    """注入模拟游戏状态（用于开发调试）。"""
    from game.state import (
        ChampionInfo, GamePhase, GameState, PlayerState, ShopChampion
    )

    demo = GameState(
        phase=GamePhase.PLANNING,
        stage="3-2",
        player=PlayerState(level=7, gold=38, hp=62, streak=-2),
        board=[
            ChampionInfo(name="Jinx", star=2, items=["Infinity Edge", "Last Whisper"]),
            ChampionInfo(name="Vi", star=2, items=["Warmog's Armor"]),
            ChampionInfo(name="Caitlyn", star=1, items=[]),
            ChampionInfo(name="Powder", star=2, items=["Rabadon's Deathcap"]),
            ChampionInfo(name="Jayce", star=1, items=[]),
            ChampionInfo(name="Heimerdinger", star=2, items=["Jeweled Gauntlet"]),
        ],
        bench=[
            ChampionInfo(name="Jinx", star=1, items=[]),
        ],
        shop=[
            ShopChampion(name="Ekko", cost=4),
            ShopChampion(name="Jinx", cost=3),
        ],
        traits={"Zaun": 4, "Enforcer": 2, "Inventor": 2},
    )

    merged = tracker.update(demo)
    if merged:
        result = engine.advise(merged)
        result["game_state"] = _state_to_dict(merged)
        await _broadcast(result)
        return {"status": "injected", "advice_count": len(result["advice"])}
    return {"status": "error"}


# ── WebSocket ──────────────────────────────────────────────────────────────────
@app.websocket("/ws")
async def websocket_endpoint(ws: WebSocket):
    """前端 Overlay 通过此端点接收实时建议推送。"""
    await ws.accept()
    _clients.add(ws)
    logger.info("新客户端连接，当前客户端数: %d", len(_clients))

    # 立即推送当前状态（如果有）
    if tracker.current:
        result = engine.advise(tracker.current)
        result["game_state"] = _state_to_dict(tracker.current)
        import json
        await ws.send_text(json.dumps(result, ensure_ascii=False))

    try:
        while True:
            # 保持连接，等待客户端断开
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        _clients.discard(ws)
        logger.info("客户端断开，当前客户端数: %d", len(_clients))
