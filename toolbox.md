# 外部接口与资源 (Toolbox)

本文档记录了项目所依赖的外部 API、第三方库及系统资源。

## 1. 核心外部接口 (APIs)

### 1.1 OpenAI API (默认)
*   **用途**：多模态截图解析。接收 base64 图片，返回 JSON 格式的结构化游戏状态。
*   **模型**：推荐使用支持视觉的最新模型，如 `gpt-4o` 或是 `gpt-4o-mini`（为了速度和成本）。
*   **认证机制**：通过环境变量 `OPENAI_API_KEY` 注入。

### 1.2 Anthropic API (备选)
*   **用途**：同 OpenAI，作为备用多模态大模型服务。
*   **模型**：推荐使用 `claude-3-5-sonnet-latest`。
*   **认证机制**：通过环境变量 `ANTHROPIC_API_KEY` 注入。

## 2. 核心第三方库依赖 (Dependencies)

### 2.1 后端依赖 (Python)
所有的 Python 依赖都记录在 `requirements.txt` 中：
*   **FastAPI / Uvicorn**: 用于构建后端的 HTTP API 及 WebSocket 服务器，并提供静态文件服务 (`StaticFiles`) 挂载前端 Overlay。
*   **Pydantic**: 负责数据的序列化、反序列化以及极类型校验（用于定义强类型的 `GameState` 等数据模型）。
*   **Pillow (PIL)**: 用于截图图像的基础处理和格式转换。
*   **mss**: 跨平台的高效屏幕捕获库，性能优于传统方法。
*   **pytest**: 单元测试框架。

### 2.2 前端依赖 (Web)
*   纯原生 HTML、CSS (Glassmorphism 玻璃态设计风格) 和原生 Javascript，无额外重型框架。
*   **WebSocket API**: 浏览器原生的双向通信接口，连接后端提供实时更新流。

## 3. 项目内部重要模块 (Project Modules)

*   `backend/capture/`: 负责使用 mss 获取屏幕画面，提取帧缓存并利用帧差进行降频（节省 API 调用成本）。
*   `backend/vision/`: 包含构建 Prompt 和发起多模态请求。
*   `backend/game/`: 提供 `GameState` 数据类及核心的状态追踪器 `StateTracker`。
*   `backend/strategy/`: 各大具体策略的顾问系统，统一由 `StrategyEngine` 进行编排。
