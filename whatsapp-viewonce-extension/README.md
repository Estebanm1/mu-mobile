# WhatsApp ViewOnce Saver - Extensión para Chrome

Extensión para navegador que permite visualizar y descargar archivos de vista única (fotos, videos y audios) de WhatsApp Web en tiempo real.

## 🚀 Características

- **Descargar fotos de vista única**: Guarda imágenes que normalmente desaparecerían después de una visualización
- **Descargar videos de vista única**: Captura videos antes de que desaparezcan
- **Descargar audios de vista única**: Guarda mensajes de audio de vista única
- **Detección automática**: Detecta automáticamente el contenido de vista única
- **Botón de descarga rápido**: Interfaz intuitiva con botón de descarga integrado
- **Sin límites de visualización**: Visualiza tantas veces como quieras
- **Estadísticas en tiempo real**: Monitorea los archivos interceptados

## 📁 Estructura del Proyecto

```
whatsapp-viewonce-extension/
├── manifest.json          # Configuración de la extensión
├── content.js             # Script principal que se ejecuta en WhatsApp Web
├── popup.html             # Interfaz de la extensión
├── popup.js               # Lógica del popup
├── icons/                 # Iconos de la extensión
│   ├── icon16.png
│   ├── icon48.png
│   └── icon128.png
└── README.md              # Este archivo
```

## 🔧 Instalación

### Método 1: Modo Desarrollador (Recomendado para pruebas)

1. Abre Google Chrome o Chromium
2. Navega a `chrome://extensions/`
3. Activa el **"Modo de desarrollador"** (interruptor en la esquina superior derecha)
4. Haz clic en **"Cargar desempaquetada"**
5. Selecciona la carpeta `whatsapp-viewonce-extension`
6. ¡Listo! La extensión estará instalada

### Método 2: Chrome Web Store (Para distribución)

1. Comprime todos los archivos de la extensión en un ZIP
2. Ve a [Chrome Web Store Developer Dashboard](https://chrome.google.com/webstore/devconsole)
3. Paga la tarifa de desarrollador ($5 USD, pago único)
4. Sube tu extensión y completa el proceso de publicación

## 📖 Uso

1. Abre [WhatsApp Web](https://web.whatsapp.com/)
2. Inicia sesión escaneando el código QR
3. Cuando recibas un mensaje de vista única, verás un botón verde **"⬇️ Descargar"** en la esquina superior derecha
4. Haz clic en el botón para descargar el archivo
5. El archivo se guardará en tu carpeta de descargas predeterminada

### Panel de Control

Haz clic en el ícono de la extensión para:
- Activar/Desactivar la extensión
- Ver estadísticas de archivos descargados
- Consultar el historial de actividad

## ⚙️ Permisos Requeridos

- **activeTab**: Para interactuar con la pestaña activa de WhatsApp Web
- **storage**: Para guardar preferencias y estadísticas
- **host_permissions**: Acceso a `https://web.whatsapp.com/*`

## 🛠️ Desarrollo

### Requisitos
- Google Chrome o Chromium versión 88 o superior
- Conocimientos básicos de JavaScript

### Modificar la Extensión

1. Edita los archivos según necesites:
   - `content.js`: Lógica principal de detección y descarga
   - `popup.html`: Interfaz del popup
   - `popup.js`: Funcionalidad del popup
   - `manifest.json`: Configuración y permisos

2. Recarga la extensión en `chrome://extensions/` haciendo clic en el botón de recargar

### Depuración

1. Abre las Herramientas de Desarrollador (F12) en WhatsApp Web
2. Ve a la consola para ver logs de la extensión
3. Los errores se mostrarán en la consola

## 🔒 Privacidad y Seguridad

- **No recopilamos datos**: Esta extensión funciona completamente en tu navegador
- **Sin servidores externos**: Todo el procesamiento es local
- **Código abierto**: Puedes auditar todo el código

## ⚠️ Aviso Legal

**Importante**: Esta extensión está diseñada para uso personal y educativo. 

- Respeta la privacidad de otras personas
- No uses esta extensión para violar la confianza de otros usuarios
- El uso indebido puede violar los Términos de Servicio de WhatsApp
- Los desarrolladores no se responsabilizan por el mal uso de esta herramienta

## 🐛 Solución de Problemas

### La extensión no detecta mensajes de vista única
- Asegúrate de que la extensión esté activada (icono verde)
- Recarga la página de WhatsApp Web
- Verifica que estés en `https://web.whatsapp.com/`

### Error al descargar
- Verifica tu conexión a internet
- Algunos archivos pueden estar cifrados o protegidos
- Intenta actualizar la página y abrir el mensaje nuevamente

### La extensión no aparece
- Verifica que el modo desarrollador esté activado
- Asegúrate de haber cargado la carpeta correcta
- Revisa la consola de errores en `chrome://extensions/`

## 📝 Licencia

MIT License - Uso libre para fines educativos y personales

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:

1. Haz un fork del proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📞 Soporte

Si tienes problemas o sugerencias, por favor reporta un issue en el repositorio.

---

**Versión**: 1.0.0  
**Compatibilidad**: Chrome 88+, Chromium, Edge, Brave  
**Última actualización**: 2024
