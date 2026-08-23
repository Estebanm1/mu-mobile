# 🚀 Viral Shorts App - Guía de Inicio Rápido

Aplicación completa que importa videos de YouTube, genera cortes de alto impacto, añade subtítulos automáticos y permite auto-postear en redes sociales.

## 📋 Requisitos Previos

- **Python 3.8+** instalado
- **FFmpeg** instalado (requerido para procesamiento de video)
- **Node.js** (opcional, solo si quieres servir el frontend con un servidor web)

### Instalar FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt update && sudo apt install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Descarga desde https://ffmpeg.org/download.html y añade al PATH

## 🔧 Instalación Paso a Paso

### 1. Clonar o copiar el proyecto

```bash
cd /workspace/viral-shorts-app
```

### 2. Crear entorno virtual (recomendado)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias Python

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

```bash
cp .env.example .env
```

Edita `.env` y añade tus API keys (opcional para funcionalidad básica):
- `YOUTUBE_API_KEY` - Para funciones avanzadas de YouTube
- `OPENAI_API_KEY` - Alternativa para transcripción
- `INSTAGRAM_ACCESS_TOKEN` - Para auto-posting en Instagram
- `TIKTOK_ACCESS_TOKEN` - Para auto-posting en TikTok

### 5. Iniciar el servidor backend

```bash
python app.py
```

El servidor se ejecutará en `http://localhost:5000`

### 6. Abrir el frontend

Abre `frontend/index.html` directamente en tu navegador, o sirve los archivos estáticos:

**Opción A - Servidor Python simple:**
```bash
cd frontend
python -m http.server 8080
```
Luego abre `http://localhost:8080`

**Opción B - Abrir directamente:**
Simplemente haz doble clic en `frontend/index.html`

## 🎯 Primeros Pasos

### Importar tu primer video

1. Abre la aplicación en tu navegador
2. Ve a la sección **"Importar Video"**
3. Pega una URL de YouTube (ej: `https://www.youtube.com/watch?v=dQw4w9WgXcQ`)
4. Haz clic en **"Importar"**
5. Espera a que se descargue el video

### Analizar y generar clips

1. Ve a la sección **"Analizar & Cortar"**
2. Selecciona el video importado del dropdown
3. Haz clic en **"Analizar Video"**
4. La IA detectará momentos virales automáticamente
5. Configura la duración de los clips (15-60 segundos)
6. Haz clic en **"Generar Clips"**

### Añadir subtítulos

1. Ve a la sección **"Subtítulos"**
2. Selecciona un clip generado
3. Elige un estilo de subtítulos (Default, Bold, Neon, etc.)
4. Selecciona el idioma (Español, English, etc.)
5. Haz clic en **"Generar Subtítulos Automáticos"**
6. Descarga el video con subtítulos quemados

### Publicar en redes sociales

1. Ve a la sección **"Publicar"**
2. Completa título, descripción y tags
3. Selecciona las plataformas (YouTube Shorts, Instagram Reels, TikTok)
4. Haz clic en **"Publicar Ahora"**

**Nota:** El auto-posting requiere configuración adicional de API keys y autenticación OAuth.

## 📁 Estructura del Proyecto

```
viral-shorts-app/
├── backend/
│   ├── app.py                 # Servidor Flask principal
│   ├── requirements.txt       # Dependencias Python
│   ├── .env.example          # Ejemplo de variables de entorno
│   ├── services/
│   │   ├── youtube_dl.py     # Descarga de videos YouTube
│   │   ├── clip_generator.py # Generación de clips virales
│   │   ├── subtitle_gen.py   # Subtítulos con Whisper
│   │   └── social_poster.py  # Auto-posting en redes
│   ├── utils/
│   │   └── video_utils.py    # Utilidades de video
│   ├── uploads/              # Videos importados (auto-generado)
│   └── outputs/              # Clips generados (auto-generado)
├── frontend/
│   ├── index.html            # Interfaz principal
│   ├── style.css             # Estilos modernos
│   └── app.js                # Lógica del cliente
└── README.md                 # Esta documentación
```

## ⚙️ Configuración de APIs para Auto-Posting

### YouTube Shorts

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto
3. Habilita "YouTube Data API v3"
4. Crea credenciales OAuth 2.0
5. Descarga el JSON de credenciales

### Instagram Reels

1. Necesitas una cuenta Business o Creator
2. Vincula tu cuenta de Instagram a una Página de Facebook
3. Ve a [Facebook Developers](https://developers.facebook.com/)
4. Crea una app y obtén el token de acceso con permisos:
   - `instagram_content_publish`
   - `pages_read_engagement`

### TikTok

1. Regístrate en [TikTok Developers](https://developers.tiktok.com/)
2. Crea una nueva app
3. Solicita acceso a "Video Upload API"
4. Obtén tu access token con scope `video.upload`

## 🛠️ Solución de Problemas

### Error: "No module named 'moviepy'"
```bash
pip install moviepy
```

### Error: "FFmpeg not found"
Instala FFmpeg según tu sistema operativo (ver Requisitos Previos)

### Error: "Whisper model download failed"
Asegúrate de tener conexión a internet. El modelo se descarga automáticamente la primera vez.

### Error: "CORS error" en el frontend
Verifica que el backend esté corriendo en `http://localhost:5000`

### Los clips se generan sin audio
Verifica que el video original tenga audio y que FFmpeg esté instalado correctamente.

## 📝 Notas Importantes

- **Derechos de autor**: Solo usa contenido que tengas permiso para usar
- **Términos de servicio**: Respeta los ToS de YouTube, Instagram y TikTok
- **Límites de API**: Las APIs gratuitas tienen límites de uso diario
- **Formato vertical**: Los clips se generan automáticamente en formato 9:16 para Shorts/Reels

## 🚀 Próximas Mejoras

- [ ] Programación de publicaciones (scheduler)
- [ ] Editor de video integrado en el frontend
- [ ] Plantillas predefinidas de estilos
- [ ] Análisis de tendencias para sugerir mejores momentos
- [ ] Exportación directa a TikTok/Instagram sin intermediarios
- [ ] Soporte para múltiples idiomas simultáneos
- [ ] Generación automática de thumbnails

## 📄 Licencia

Este proyecto es para fines educativos y de desarrollo personal. Asegúrate de cumplir con los términos de servicio de todas las plataformas utilizadas.
