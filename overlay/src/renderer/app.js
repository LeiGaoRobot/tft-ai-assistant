/**
 * Overlay 前端逻辑 — WebSocket 连接后端并实时更新 UI。
 */

const WS_URL = "ws://127.0.0.1:8765/ws";
const RECONNECT_DELAY = 3000;

// DOM 元素
const $stage = document.getElementById("valStage");
const $level = document.getElementById("valLevel");
const $gold  = document.getElementById("valGold");
const $hp    = document.getElementById("valHP");
const $adviceList = document.getElementById("adviceList");
const $traitsList = document.getElementById("traitsList");
const $connDot  = document.getElementById("connDot");
const $connText = document.getElementById("connText");

let ws = null;
let reconnectTimer = null;

// ── WebSocket 连接 ──

function connect() {
  ws = new WebSocket(WS_URL);

  ws.onopen = () => {
    setConnected(true);
    ws.send(JSON.stringify({ action: "start" }));
  };

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data);
      if (data.type === "update") {
        updateState(data.state);
        updateAdvice(data.advice);
      }
    } catch (e) {
      console.error("解析消息失败:", e);
    }
  };

  ws.onclose = () => {
    setConnected(false);
    scheduleReconnect();
  };

  ws.onerror = () => {
    ws.close();
  };
}

function scheduleReconnect() {
  if (reconnectTimer) return;
  reconnectTimer = setTimeout(() => {
    reconnectTimer = null;
    connect();
  }, RECONNECT_DELAY);
}

function setConnected(connected) {
  $connDot.classList.toggle("connected", connected);
  $connText.textContent = connected ? "已连接" : "未连接 · 重连中...";
}

// ── 更新 UI ──

function updateState(state) {
  $stage.textContent = state.stage || "--";
  $level.textContent = state.level || "--";
  $gold.textContent = state.gold ?? "--";
  $hp.textContent = state.hp ?? "--";

  // 血量颜色
  const hp = state.hp || 100;
  if (hp <= 20) {
    $hp.style.color = "#ff4444";
  } else if (hp <= 50) {
    $hp.style.color = "#ff9800";
  } else {
    $hp.style.color = "#4caf50";
  }

  // 羁绊
  if (state.traits && Object.keys(state.traits).length > 0) {
    $traitsList.innerHTML = Object.entries(state.traits)
      .map(([name, count]) =>
        `<div class="trait-badge">${name} <span class="trait-count">${count}</span></div>`
      )
      .join("");
  }
}

function updateAdvice(advice) {
  if (!advice || advice.length === 0) {
    $adviceList.innerHTML = '<div class="advice-empty">暂无建议</div>';
    return;
  }

  $adviceList.innerHTML = advice
    .map((a) => `
      <div class="advice-card" data-priority="${a.priority}">
        <div class="advice-message">${escapeHtml(a.message)}</div>
        ${a.detail ? `<div class="advice-detail">${escapeHtml(a.detail)}</div>` : ""}
      </div>
    `)
    .join("");
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

// ── 窗口控制 ──

document.getElementById("btnMinimize")?.addEventListener("click", () => {
  window.tftAPI?.minimizeWindow();
});

document.getElementById("btnClose")?.addEventListener("click", () => {
  window.tftAPI?.hideWindow();
});

// ── 启动 ──
connect();
