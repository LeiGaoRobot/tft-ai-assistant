"""Prompt 模板 — 指导多模态 AI 从截图中提取 TFT 游戏状态。"""

SYSTEM_PROMPT = """\
You are a Teamfight Tactics (TFT) game state extraction AI.
You analyze screenshots of TFT gameplay and extract structured game information.
Be precise and only report what you can confidently identify from the image.
If you cannot identify something clearly, mark it as null/unknown.
Respond ONLY with valid JSON, no markdown fences, no extra text.
"""

EXTRACT_STATE_PROMPT = """\
Analyze this TFT screenshot and extract the game state as JSON:

{
  "phase": "planning|pvp|pve|carousel|unknown",
  "stage": "e.g. 3-2 or null",
  "player": {
    "level": <int or null>,
    "gold": <int or null>,
    "hp": <int or null>,
    "xp": "e.g. 2/6 or null"
  },
  "board": [
    {"name": "<champion>", "star": <1-3>, "items": ["<item1>"], "position": [<row>, <col>]}
  ],
  "bench": [
    {"name": "<champion>", "star": <1-3>, "items": []}
  ],
  "shop": [
    {"name": "<champion>", "cost": <1-5>}
  ],
  "traits": {"<trait_name>": <active_count>},
  "opponents_visible": ["<summoner_name>"]
}

Rules:
- "board": only list champions you can clearly see placed on the hexagonal board.
- "bench": champions sitting in the bench area below the board.
- "shop": list all 5 shop slots. If a slot is empty or already purchased, omit it.
- "traits": list active traits shown in the left sidebar with their activation count.
- "position": use [row, col] where row 0 = front row, col 0 = leftmost hex.
- If a field is not visible or unclear, use null.
"""

QUICK_ECONOMY_PROMPT = """\
Look at this TFT screenshot and tell me ONLY the basic economy info as JSON:

{
  "level": <int or null>,
  "gold": <int or null>,
  "hp": <int or null>,
  "stage": "e.g. 3-2 or null",
  "phase": "planning|pvp|pve|carousel|unknown"
}

Respond with ONLY the JSON, nothing else.
"""
