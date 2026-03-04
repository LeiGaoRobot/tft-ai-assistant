"""多模态 AI 视觉分析器 — 将截图发送给 AI API，提取结构化 TFT 游戏状态。"""

from __future__ import annotations

import base64
import json
import logging
from io import BytesIO
from typing import Optional

from PIL import Image

import config
from game.state import ChampionInfo, GamePhase, GameState, PlayerState, ShopChampion
from vision.prompts import EXTRACT_STATE_PROMPT, QUICK_ECONOMY_PROMPT, SYSTEM_PROMPT

logger = logging.getLogger(__name__)


def _pil_to_b64(image: Image.Image, quality: int = 60) -> str:
    """将 PIL Image 压缩为 JPEG 并返回 base64 字符串。"""
    buf = BytesIO()
    image.convert("RGB").save(buf, format="JPEG", quality=quality)
    return base64.b64encode(buf.getvalue()).decode()


def _parse_state_json(raw: str) -> Optional[GameState]:
    """将 AI 返回的 JSON 字符串解析为 GameState。容错处理。"""
    try:
        # 去掉可能的 markdown code fence
        text = raw.strip()
        if text.startswith("```"):
            lines = text.splitlines()
            text = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])

        data = json.loads(text)

        player_data = data.get("player") or {}
        player = PlayerState(
            level=player_data.get("level") or 1,
            gold=player_data.get("gold") or 0,
            hp=player_data.get("hp") or 100,
            xp=player_data.get("xp"),
        )

        board = [
            ChampionInfo(
                name=c.get("name", ""),
                star=c.get("star", 1),
                items=c.get("items") or [],
                position=tuple(c["position"]) if c.get("position") else None,
            )
            for c in (data.get("board") or [])
            if c.get("name")
        ]

        bench = [
            ChampionInfo(
                name=c.get("name", ""),
                star=c.get("star", 1),
                items=c.get("items") or [],
            )
            for c in (data.get("bench") or [])
            if c.get("name")
        ]

        shop = [
            ShopChampion(
                name=c.get("name", ""),
                cost=c.get("cost", 1),
            )
            for c in (data.get("shop") or [])
            if c.get("name")
        ]

        phase_str = data.get("phase", "unknown")
        try:
            phase = GamePhase(phase_str)
        except ValueError:
            phase = GamePhase.UNKNOWN

        return GameState(
            phase=phase,
            stage=data.get("stage"),
            player=player,
            board=board,
            bench=bench,
            shop=shop,
            traits=data.get("traits") or {},
            opponents_visible=data.get("opponents_visible") or [],
            raw_text=raw,
        )

    except Exception as exc:
        logger.warning("解析 AI 返回 JSON 失败: %s | raw=%s", exc, raw[:200])
        return None


class VisionAnalyzer:
    """调用多模态 AI API 分析 TFT 截图。"""

    def __init__(self) -> None:
        self.provider = config.VISION_PROVIDER

        if self.provider == "openai":
            from openai import OpenAI
            self._client = OpenAI(api_key=config.OPENAI_API_KEY)
            self._model = config.OPENAI_MODEL
        elif self.provider == "anthropic":
            from anthropic import Anthropic
            self._client = Anthropic(api_key=config.ANTHROPIC_API_KEY)
            self._model = config.ANTHROPIC_MODEL
        else:
            raise ValueError(f"不支持的 VISION_PROVIDER: {self.provider}")

    def analyze(self, image: Image.Image, quick: bool = False) -> Optional[GameState]:
        """
        分析截图，返回 GameState。
        quick=True 时只提取基础经济信息（更快更便宜）。
        返回 None 表示分析失败。
        """
        b64 = _pil_to_b64(image, quality=config.CAPTURE_QUALITY)
        prompt = QUICK_ECONOMY_PROMPT if quick else EXTRACT_STATE_PROMPT

        try:
            raw = self._call_api(b64, prompt)
            state = _parse_state_json(raw)
            return state
        except Exception as exc:
            logger.error("AI API 调用失败: %s", exc)
            return None

    def _call_api(self, b64_image: str, user_prompt: str) -> str:
        """调用对应的 AI API。"""
        if self.provider == "openai":
            return self._call_openai(b64_image, user_prompt)
        elif self.provider == "anthropic":
            return self._call_anthropic(b64_image, user_prompt)
        elif self.provider == "gemini":
            return self._call_gemini(b64_image, user_prompt)
        else:
            raise ValueError("Unknown provider")

    def _call_openai(self, b64_image: str, user_prompt: str) -> str:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{b64_image}",
                                "detail": "low",
                            },
                        },
                        {"type": "text", "text": user_prompt},
                    ],
                },
            ],
            max_tokens=1024,
            temperature=0,
        )
        return response.choices[0].message.content or ""

    def _call_anthropic(self, b64_image: str, user_prompt: str) -> str:
        response = self._client.messages.create(
            model=self._model,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {
                                "type": "base64",
                                "media_type": "image/jpeg",
                                "data": b64_image,
                            },
                        },
                        {"type": "text", "text": user_prompt},
                    ],
                }
            ],
            max_tokens=1024,
        )
        return response.content[0].text if response.content else ""

    def _call_gemini(self, b64_image: str, user_prompt: str) -> str:
        from google import genai
        
        # 将 base64 转换回字节用于 Gemini Part
        image_bytes = base64.b64decode(b64_image)
        
        response = self._client.models.generate_content(
            model=self._model,
            contents=[
                genai.types.Part.from_bytes(
                    data=image_bytes,
                    mime_type="image/jpeg",
                ),
                user_prompt,
            ],
            config=genai.types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0,
                max_output_tokens=1024,
            )
        )
        return response.text or ""
