/* 六级真题通 预加载脚本：只向页面暴露更新能力，不暴露 Node。 */
'use strict';

const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('CET6_UPDATE', {
  check: () => ipcRenderer.invoke('cet6-update:check'),
  downloadAndInstall: (opts) => ipcRenderer.invoke('cet6-update:install', opts || {}),
  installReady: () => ipcRenderer.invoke('cet6-update:install-ready'),
  onProgress: (cb) => {
    if (typeof cb !== 'function') return function () {};
    const listener = (_event, data) => {
      try { cb(data); } catch (e) { /* ignore */ }
    };
    ipcRenderer.on('cet6-update:progress', listener);
    return () => ipcRenderer.removeListener('cet6-update:progress', listener);
  }
});

contextBridge.exposeInMainWorld('CET6_SYNC', {
  request: (opts) => ipcRenderer.invoke('cet6-sync:request', opts || {})
});
