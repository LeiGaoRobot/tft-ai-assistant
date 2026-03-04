# 🎮 TFT AI 实时助手

基于屏幕捕获 + 多模态 AI 的云顶之弈（Teamfight Tactics）实时辅助工具。

## 功能

- **屏幕捕获** — 定时截取游戏画面
- **AI 局势识别** — 多模态 AI（GPT-4o / Claude）解析阶段、金币、血量、棋子、装备
- **经济建议** — 存钱/升级/搜索时机智能提示
- **Overlay 提示** — 透明悬浮窗实时展示建议，Cmd+Shift+T 切换显示

## 快速开始

### 1. 配置环境

```bash
# 后端
cd backend
cp .env.example .env
# 编辑 .env 填入你的 API Key

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 启动后端

```bash
cd backend
uvicorn main:app --host 127.0.0.1 --port 8765
```

### 3. 启动 Overlay

```bash
cd overlay
npm install
npm start
```

### 4. 开始游戏

打开 TFT 开始对局，Overlay 会自动截屏分析并显示建议。

## 🪟 Windows 专属安装与打包指南

基于核心原理，本项目**原生支持 Windows** 并在 Windows 上享有最佳体验（因为英雄联盟客户端原生就在 Windows 运行）。

### 打包为独立可执行文件 (EXE)
为了方便最终玩家使用，可以在 `overlay` 目录下运行打包命令，将其构建为一个独立的 EXE 文件，这样用户就无需安装 Node.js：

```bash
cd overlay
npm install
npm run build
```

打包完成后，提取 `overlay/dist` 目录下的安装包或 Portable 绿色版发布即可。

> **⚠️ 提示**
> 后端 Python 端建议使用 [PyInstaller](https://pyinstaller.org/) 进行打包：
> `pip install pyinstaller`
> `pyinstaller --onefile --noconsole main.py`
> 这样可以彻底脱离开发环境。

### 全屏 VS 无边框要求
在运行 TFT / 英雄联盟时，请务必保证视频设置里的模式为 **无边框 (Borderless)** 而不是全屏独占。前端的 Electron 透明遮罩才能完美叠加在游戏窗口之上。

## 快捷键

| 快捷键 | 功能 |
|--------|------|
| `Cmd+Shift+T` | 切换 Overlay 显示/隐藏 |

## 项目结构

```
tft-ai-assistant/
├── backend/          # Python 后端 (FastAPI + WebSocket)
│   ├── capture/      # 屏幕捕获 + 帧差检测
│   ├── vision/       # AI 视觉分析 + Prompt 模板
│   ├── game/         # 游戏状态模型 + 追踪器
│   ├── strategy/     # 策略引擎 (经济/阵容/装备)
│   └── main.py       # FastAPI 入口
├── overlay/          # Electron Overlay 前端
│   └── src/          # 主进程 + 透明窗口 UI
└── README.md
```

## 技术栈

- **后端**: Python, FastAPI, mss, OpenAI / Anthropic API
- **前端**: Electron (透明窗口), HTML/CSS/JS, WebSocket
- **AI**: GPT-4o / Claude Vision (多模态图像理解)

## 注意事项

- 本工具仅通过屏幕截图分析，**不读取游戏内存、不注入进程**
- AI API 调用有成本，约 $0.01-0.03/次截图分析
- 帧差检测可跳过相似帧，节省 API 调用
