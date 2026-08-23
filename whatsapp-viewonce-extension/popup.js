// WhatsApp ViewOnce Saver - Popup Script
document.addEventListener('DOMContentLoaded', function() {
  const toggleBtn = document.getElementById('toggleBtn');
  const statusIndicator = document.getElementById('statusIndicator');
  const interceptCount = document.getElementById('interceptCount');
  const lastActivity = document.getElementById('lastActivity');

  let isEnabled = true;
  let stats = {
    count: 0,
    lastActivity: null
  };

  // Cargar estado guardado
  chrome.storage.local.get(['extensionEnabled', 'stats'], (result) => {
    if (result.extensionEnabled !== undefined) {
      isEnabled = result.extensionEnabled;
      updateUI();
    }
    
    if (result.stats) {
      stats = result.stats;
      updateStats();
    }
  });

  // Evento de toggle
  toggleBtn.addEventListener('click', () => {
    isEnabled = !isEnabled;
    
    // Guardar estado
    chrome.storage.local.set({ extensionEnabled: isEnabled });
    
    // Notificar al content script
    chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
      if (tabs[0]) {
        chrome.tabs.sendMessage(tabs[0].id, {
          action: 'toggleExtension',
          enabled: isEnabled
        });
      }
    });
    
    updateUI();
  });

  // Actualizar UI según estado
  function updateUI() {
    if (isEnabled) {
      statusIndicator.textContent = 'Activo';
      statusIndicator.className = 'status-indicator status-active';
      toggleBtn.textContent = 'Desactivar Extensión';
      toggleBtn.className = 'toggle-btn active';
    } else {
      statusIndicator.textContent = 'Inactivo';
      statusIndicator.className = 'status-indicator status-inactive';
      toggleBtn.textContent = 'Activar Extensión';
      toggleBtn.className = 'toggle-btn inactive';
    }
  }

  // Actualizar estadísticas
  function updateStats() {
    interceptCount.textContent = stats.count;
    
    if (stats.lastActivity) {
      const date = new Date(stats.lastActivity);
      lastActivity.textContent = date.toLocaleTimeString();
    } else {
      lastActivity.textContent = '--';
    }
  }

  // Escuchar actualizaciones de estadísticas
  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'updateStats') {
      stats.count++;
      stats.lastActivity = new Date().toISOString();
      
      chrome.storage.local.set({ stats: stats });
      updateStats();
    }
  });

  // Obtener estadísticas actuales del content script
  chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
    if (tabs[0]) {
      try {
        chrome.tabs.sendMessage(tabs[0].id, {
          action: 'getInterceptedMessages'
        }, (response) => {
          if (response && response.messages) {
            stats.count = response.messages.length;
            if (stats.count > 0) {
              const lastMsg = response.messages[response.messages.length - 1];
              stats.lastActivity = lastMsg[1].timestamp;
            }
            updateStats();
          }
        });
      } catch (e) {
        console.log('No se pudo conectar con la pestaña de WhatsApp');
      }
    }
  });
});
