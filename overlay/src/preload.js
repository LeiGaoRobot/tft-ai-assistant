/**
 * Preload 脚本 — 安全地向渲染进程暴露 API。
 */
const { contextBridge, ipcRenderer } = require("electron");

contextBridge.exposeInMainWorld("tftAPI", {
  platform: process.platform,
  version: "0.1.0",
  minimizeWindow: () => ipcRenderer.send("minimize-window"),
  hideWindow: () => ipcRenderer.send("hide-window"),
});
