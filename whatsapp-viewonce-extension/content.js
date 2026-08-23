// WhatsApp ViewOnce Saver - Content Script
// Este script intercepta y permite descargar archivos de vista única

(function() {
  'use strict';

  // Estado de la extensión
  let isEnabled = true;
  let interceptedMessages = new Map();

  // Escuchar mensajes del popup
  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === 'toggleExtension') {
      isEnabled = request.enabled;
      sendResponse({ status: isEnabled ? 'activada' : 'desactivada' });
    } else if (request.action === 'getInterceptedMessages') {
      sendResponse({ messages: Array.from(interceptedMessages.entries()) });
    }
    return true;
  });

  // Función para detectar y procesar mensajes de vista única
  function observeDOM() {
    if (!isEnabled) return;

    const observer = new MutationObserver((mutations) => {
      mutations.forEach((mutation) => {
        mutation.addedNodes.forEach((node) => {
          if (node.nodeType === 1) { // Element node
            checkForViewOnceContent(node);
            if (node.querySelectorAll) {
              node.querySelectorAll('*').forEach(checkForViewOnceContent);
            }
          }
        });
      });
    });

    observer.observe(document.body, {
      childList: true,
      subtree: true
    });
  }

  // Verificar si un nodo contiene contenido de vista única
  function checkForViewOnceContent(node) {
    // Detectar imágenes de vista única
    if (node.tagName === 'IMG' && node.src.includes('view-once')) {
      addDownloadButton(node, 'image');
    }
    
    // Detectar videos de vista única
    if (node.tagName === 'VIDEO' || (node.tagName === 'DIV' && node.querySelector('video'))) {
      const video = node.tagName === 'VIDEO' ? node : node.querySelector('video');
      if (video && video.src && video.src.includes('view-once')) {
        addDownloadButton(video, 'video');
      }
    }

    // Detectar contenedores de mensajes que podrían tener contenido de vista única
    if (node.classList && node.classList.contains('message-in')) {
      processMessageContainer(node);
    }
  }

  // Procesar contenedor de mensaje
  function processMessageContainer(container) {
    // Buscar indicadores de vista única
    const viewOnceIndicators = [
      'view-once',
      'vcard-view-once',
      'media-view-once'
    ];

    const hasViewOnce = Array.from(container.classList).some(cls => 
      viewOnceIndicators.some(indicator => cls.includes(indicator))
    ) || container.innerHTML.includes('view-once');

    if (hasViewOnce || container.querySelector('[data-icon="media-view-once"]')) {
      // Buscar elementos multimedia dentro del contenedor
      const img = container.querySelector('img[data-preview]');
      const video = container.querySelector('video');
      const audio = container.querySelector('audio');

      if (img && img.src) {
        addDownloadButton(img, 'image', container);
      }
      if (video && video.src) {
        addDownloadButton(video, 'video', container);
      }
      if (audio && audio.src) {
        addDownloadButton(audio, 'audio', container);
      }
    }
  }

  // Agregar botón de descarga
  function addDownloadButton(element, type, container = null) {
    if (element.dataset.downloadButtonAdded) return;
    
    element.dataset.downloadButtonAdded = 'true';
    
    const button = document.createElement('button');
    button.className = 'viewonce-download-btn';
    button.innerHTML = '⬇️ Descargar';
    button.style.cssText = `
      position: absolute;
      top: 10px;
      right: 10px;
      background: #25D366;
      color: white;
      border: none;
      padding: 8px 12px;
      border-radius: 5px;
      cursor: pointer;
      z-index: 1000;
      font-weight: bold;
      box-shadow: 0 2px 5px rgba(0,0,0,0.2);
    `;

    button.addEventListener('click', (e) => {
      e.preventDefault();
      e.stopPropagation();
      downloadMedia(element, type);
    });

    // Posicionar el botón correctamente
    const targetElement = element.tagName === 'VIDEO' || element.tagName === 'AUDIO' ? 
      element.parentElement : element;
    
    if (targetElement.style.position !== 'relative' && 
        targetElement.style.position !== 'absolute') {
      targetElement.style.position = 'relative';
    }
    
    targetElement.appendChild(button);

    // Guardar referencia
    const messageId = generateMessageId();
    interceptedMessages.set(messageId, {
      type: type,
      timestamp: new Date().toISOString(),
      element: element
    });
  }

  // Función principal de descarga
  async function downloadMedia(element, type) {
    try {
      let mediaUrl = element.src;
      
      // Si no hay src directo, intentar obtener del blob o data-url
      if (!mediaUrl && element.currentSrc) {
        mediaUrl = element.currentSrc;
      }

      if (!mediaUrl) {
        showNotification('No se pudo obtener la URL del archivo', 'error');
        return;
      }

      // Fetch del archivo
      const response = await fetch(mediaUrl);
      const blob = await response.blob();
      
      // Crear URL temporal
      const downloadUrl = URL.createObjectURL(blob);
      
      // Crear enlace de descarga
      const a = document.createElement('a');
      a.href = downloadUrl;
      
      // Generar nombre de archivo
      const extension = getFileExtension(type, blob.type);
      const timestamp = new Date().getTime();
      a.download = `whatsapp-viewonce-${type}-${timestamp}.${extension}`;
      
      // Simular click
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      
      // Limpiar URL temporal
      setTimeout(() => URL.revokeObjectURL(downloadUrl), 100);
      
      showNotification(`Archivo ${type} descargado exitosamente`, 'success');
      
    } catch (error) {
      console.error('Error al descargar:', error);
      showNotification('Error al descargar el archivo', 'error');
    }
  }

  // Obtener extensión del archivo
  function getFileExtension(type, mimeType) {
    if (mimeType) {
      if (mimeType.includes('image/jpeg') || mimeType.includes('image/jpg')) return 'jpg';
      if (mimeType.includes('image/png')) return 'png';
      if (mimeType.includes('image/gif')) return 'gif';
      if (mimeType.includes('image/webp')) return 'webp';
      if (mimeType.includes('video/mp4')) return 'mp4';
      if (mimeType.includes('video/webm')) return 'webm';
      if (mimeType.includes('audio/mpeg')) return 'mp3';
      if (mimeType.includes('audio/ogg')) return 'ogg';
      if (mimeType.includes('audio/wav')) return 'wav';
    }
    
    switch(type) {
      case 'image': return 'jpg';
      case 'video': return 'mp4';
      case 'audio': return 'mp3';
      default: return 'bin';
    }
  }

  // Generar ID único para mensaje
  function generateMessageId() {
    return 'msg_' + Math.random().toString(36).substr(2, 9);
  }

  // Mostrar notificación
  function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = 'viewonce-notification';
    notification.textContent = message;
    notification.style.cssText = `
      position: fixed;
      bottom: 20px;
      right: 20px;
      background: ${type === 'success' ? '#25D366' : type === 'error' ? '#dc3545' : '#007bff'};
      color: white;
      padding: 12px 20px;
      border-radius: 5px;
      z-index: 10000;
      box-shadow: 0 2px 10px rgba(0,0,0,0.3);
      animation: slideIn 0.3s ease-out;
    `;

    document.body.appendChild(notification);
    
    setTimeout(() => {
      notification.style.opacity = '0';
      notification.style.transition = 'opacity 0.3s';
      setTimeout(() => document.body.removeChild(notification), 300);
    }, 3000);
  }

  // Inicializar cuando el DOM esté listo
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', observeDOM);
  } else {
    observeDOM();
  }

  // También observar cambios dinámicos en el DOM de WhatsApp
  setInterval(() => {
    if (isEnabled) {
      const messageContainers = document.querySelectorAll('.message-in, .message-out');
      messageContainers.forEach(processMessageContainer);
    }
  }, 2000);

  console.log('WhatsApp ViewOnce Saver: Extension cargada y activa');
})();
