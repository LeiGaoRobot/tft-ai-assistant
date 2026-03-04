const WS_URL = 'ws://localhost:8000/ws';

const elements = {
    dot: document.getElementById('connection-dot'),
    text: document.getElementById('connection-text'),
    stage: document.getElementById('stage-info'),
    phase: document.getElementById('phase-info'),
    container: document.getElementById('advice-container'),
    template: document.getElementById('advice-template')
};

function connect() {
    const ws = new WebSocket(WS_URL);

    ws.onopen = () => {
        elements.dot.className = 'dot green';
        elements.text.textContent = 'AI 助理已连接';
        elements.container.innerHTML = '<div class="placeholder">等待游戏数据...</div>';
    };

    ws.onclose = () => {
        elements.dot.className = 'dot red';
        elements.text.textContent = '已断开，正在重连...';
        setTimeout(connect, 3000); // 3秒后自动重连
    };

    ws.onerror = (err) => {
        console.error('WebSocket Error:', err);
    };

    ws.onmessage = (event) => {
        try {
            const data = JSON.parse(event.data);
            updateUI(data);
        } catch (e) {
            console.error('Failed to parse message', e);
        }
    };
}

const CATEGORY_MAP = {
    'economy': '经济策略',
    'comp': '阵容分析',
    'item': '装备建议'
};

const PHASE_MAP = {
    'planning': '备战期',
    'pvp': '对战期',
    'pve': '打野期',
    'carousel': '选秀期',
    'unknown': '未知'
};

function updateUI(data) {
    // 1. 更新顶部游戏状态
    const state = data.game_state;
    if (state) {
        elements.stage.textContent = `阶段: ${state.stage || '--'}`;
        elements.phase.textContent = PHASE_MAP[state.phase] || state.phase;
    }

    // 2. 渲染建议列表
    const advices = data.advice || [];
    elements.container.innerHTML = ''; // 清空容器
    
    if (advices.length === 0) {
        elements.container.innerHTML = '<div class="placeholder">当前局面良好，暂无建议</div>';
        return;
    }

    advices.forEach(advice => {
        const clone = elements.template.content.cloneNode(true);
        const card = clone.querySelector('.advice-card');
        
        card.setAttribute('data-category', advice.category);
        clone.querySelector('.category-badge').textContent = CATEGORY_MAP[advice.category] || advice.category;
        
        // 渲染星星
        clone.querySelector('.priority-stars').textContent = '★'.repeat(advice.priority);
        
        clone.querySelector('.message').textContent = advice.message;
        
        const detailEl = clone.querySelector('.detail');
        if (advice.detail) {
            detailEl.textContent = advice.detail;
        } else {
            detailEl.style.display = 'none';
        }

        elements.container.appendChild(clone);
    });
}

// 启动连接
connect();
