/**
 * Electron 主进程 — 创建透明无边框 overlay 窗口。
 */
const { app, BrowserWindow, globalShortcut, ipcMain } = require("electron");
const path = require("path");

let mainWindow = null;
let isVisible = true;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 380,
    height: 600,
    x: 20,
    y: 100,
    transparent: true,
    frame: false,
    alwaysOnTop: true,
    skipTaskbar: true,
    resizable: true,
    hasShadow: false,
    // macOS 特有：在全屏应用上也能显示
    type: "panel",
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
      nodeIntegration: false,
    },
  });

  // 让窗口不捕获鼠标（穿透点击），但 overlay 区域本身可交互
  mainWindow.setIgnoreMouseEvents(false);

  mainWindow.loadFile(path.join(__dirname, "renderer", "index.html"));

  // 开发环境打开 DevTools
  if (process.argv.includes("--dev")) {
    mainWindow.webContents.openDevTools({ mode: "detach" });
  }
}

app.whenReady().then(() => {
  createWindow();

  // 快捷键切换显示/隐藏
  globalShortcut.register("CommandOrControl+Shift+T", () => {
    if (isVisible) {
      mainWindow.hide();
    } else {
      mainWindow.show();
    }
    isVisible = !isVisible;
  });

  // 处理渲染进程的控制请求
  ipcMain.on("minimize-window", () => {
    if (mainWindow) mainWindow.minimize();
  });

  ipcMain.on("hide-window", () => {
    if (mainWindow) {
      mainWindow.hide();
      isVisible = false;
    }
  });
});

app.on("will-quit", () => {
  globalShortcut.unregisterAll();
});

app.on("window-all-closed", () => {
  app.quit();
});
