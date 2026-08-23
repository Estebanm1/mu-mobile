// Background service worker para interceptar solicitudes de red
const interceptedUrls = new Set();

chrome.webRequest.onBeforeRequest.addListener(
  (details) => {
    // Interceptamos solicitudes de medios de WhatsApp
    if (details.url.includes('whatsapp.net') && 
        (details.url.includes('/mms-') || 
         details.url.includes('/v/t') || 
         details.url.match(/\.(jpg|jpeg|png|gif|mp4|webm|ogg|opus|aac)$/i))) {
      
      interceptedUrls.add(details.url);
      
      // Guardamos en storage para que el content script pueda acceder
      chrome.storage.local.set({ lastInterceptedUrl: details.url });
    }
  },
  { urls: ["https://*.whatsapp.net/*"] },
  ["requestBody"]
);

// Escuchar mensajes del content script
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.action === 'getInterceptedUrls') {
    sendResponse({ urls: Array.from(interceptedUrls) });
  } else if (request.action === 'downloadFile') {
    // Descargar archivo directamente
    chrome.downloads.download({
      url: request.url,
      filename: request.filename,
      saveAs: false
    }, (downloadId) => {
      sendResponse({ success: true, downloadId });
    });
    return true; // Mantener el canal abierto para respuesta asíncrona
  } else if (request.action === 'clearInterceptedUrls') {
    interceptedUrls.clear();
    sendResponse({ success: true });
  }
});

// Limpiar URLs antiguas periódicamente
setInterval(() => {
  if (interceptedUrls.size > 100) {
    const urlsArray = Array.from(interceptedUrls);
    urlsArray.slice(0, 50).forEach(url => interceptedUrls.delete(url));
  }
}, 60000);
