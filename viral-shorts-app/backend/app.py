"""
Servidor Flask para Viral Shorts App
Gestiona la descarga de videos, generación de clips, subtítulos y auto-posting
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import os
import json
from datetime import datetime
from dotenv import load_dotenv

# Importar servicios
from services.youtube_dl import YouTubeDownloader
from services.clip_generator import ClipGenerator
from services.subtitle_gen import SubtitleGenerator
from services.social_poster import SocialPoster
from utils.video_utils import VideoUtils

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuración
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Inicializar servicios
yt_downloader = YouTubeDownloader(UPLOAD_FOLDER)
clip_generator = ClipGenerator()
subtitle_gen = SubtitleGenerator()
social_poster = SocialPoster()
video_utils = VideoUtils()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Verificar estado del servidor"""
    return jsonify({'status': 'ok', 'timestamp': datetime.now().isoformat()})

@app.route('/api/import', methods=['POST'])
def import_video():
    """Importar video desde YouTube"""
    try:
        data = request.json
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL requerida'}), 400
        
        # Descargar video
        video_info = yt_downloader.download(url)
        
        if video_info.get('success'):
            return jsonify({
                'success': True,
                'message': 'Video importado exitosamente',
                'data': video_info
            })
        else:
            return jsonify({'error': video_info.get('error', 'Error al descargar')}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_video():
    """Analizar video para detectar momentos virales"""
    try:
        data = request.json
        video_path = data.get('video_path')
        
        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': 'Archivo de video no encontrado'}), 404
        
        # Analizar video para encontrar momentos de alto impacto
        moments = clip_generator.analyze_video(video_path)
        
        return jsonify({
            'success': True,
            'moments': moments,
            'duration': video_utils.get_duration(video_path)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/generate-clips', methods=['POST'])
def generate_clips():
    """Generar clips a partir de momentos detectados"""
    try:
        data = request.json
        video_path = data.get('video_path')
        moments = data.get('moments', [])
        clip_duration = data.get('clip_duration', 60)  # Duración predeterminada 60s
        
        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': 'Archivo de video no encontrado'}), 404
        
        if not moments:
            return jsonify({'error': 'No se proporcionaron momentos'}), 400
        
        # Generar clips
        clips = clip_generator.create_clips(video_path, moments, clip_duration, OUTPUT_FOLDER)
        
        return jsonify({
            'success': True,
            'clips': clips,
            'count': len(clips)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/add-subtitles', methods=['POST'])
def add_subtitles():
    """Añadir subtítulos automáticos a un clip"""
    try:
        data = request.json
        clip_path = data.get('clip_path')
        style = data.get('style', 'default')  # Estilo de subtítulos
        language = data.get('language', 'es')
        
        if not clip_path or not os.path.exists(clip_path):
            return jsonify({'error': 'Archivo de clip no encontrado'}), 404
        
        # Generar y añadir subtítulos
        result = subtitle_gen.generate_and_burn(clip_path, style, language, OUTPUT_FOLDER)
        
        if result.get('success'):
            return jsonify({
                'success': True,
                'output_path': result['output_path'],
                'subtitles': result.get('subtitles', [])
            })
        else:
            return jsonify({'error': result.get('error', 'Error al generar subtítulos')}), 500
            
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/transcribe', methods=['POST'])
def transcribe_audio():
    """Transcribir audio de un video"""
    try:
        data = request.json
        video_path = data.get('video_path')
        language = data.get('language', 'es')
        
        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': 'Archivo de video no encontrado'}), 404
        
        # Transcribir audio
        transcription = subtitle_gen.transcribe(video_path, language)
        
        return jsonify({
            'success': True,
            'transcription': transcription
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/post', methods=['POST'])
def post_to_social():
    """Publicar clip en redes sociales"""
    try:
        data = request.json
        clip_path = data.get('clip_path')
        platforms = data.get('platforms', [])  # ['youtube', 'instagram', 'tiktok']
        title = data.get('title', '')
        description = data.get('description', '')
        tags = data.get('tags', [])
        
        if not clip_path or not os.path.exists(clip_path):
            return jsonify({'error': 'Archivo de clip no encontrado'}), 404
        
        if not platforms:
            return jsonify({'error': 'Selecciona al menos una plataforma'}), 400
        
        # Publicar en redes seleccionadas
        results = social_poster.post_multiple(clip_path, platforms, title, description, tags)
        
        return jsonify({
            'success': True,
            'results': results
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/download/<filename>', methods=['GET'])
def download_file(filename):
    """Descargar archivo generado"""
    try:
        file_path = os.path.join(OUTPUT_FOLDER, filename)
        
        if not os.path.exists(file_path):
            return jsonify({'error': 'Archivo no encontrado'}), 404
        
        return send_file(file_path, as_attachment=True)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/videos', methods=['GET'])
def list_videos():
    """Listar videos disponibles"""
    try:
        videos = []
        for filename in os.listdir(UPLOAD_FOLDER):
            if filename.endswith(('.mp4', '.mkv', '.avi')):
                file_path = os.path.join(UPLOAD_FOLDER, filename)
                videos.append({
                    'filename': filename,
                    'path': file_path,
                    'size': os.path.getsize(file_path),
                    'created': datetime.fromtimestamp(os.path.getctime(file_path)).isoformat()
                })
        
        return jsonify({'videos': videos})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/clips', methods=['GET'])
def list_clips():
    """Listar clips generados"""
    try:
        clips = []
        for filename in os.listdir(OUTPUT_FOLDER):
            if filename.endswith(('.mp4', '.mov')) and 'subtitled' in filename:
                file_path = os.path.join(OUTPUT_FOLDER, filename)
                clips.append({
                    'filename': filename,
                    'path': file_path,
                    'size': os.path.getsize(file_path),
                    'created': datetime.fromtimestamp(os.path.getctime(file_path)).isoformat()
                })
        
        return jsonify({'clips': clips})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Iniciando Viral Shorts App Server...")
    print("📁 Carpeta de uploads:", os.path.abspath(UPLOAD_FOLDER))
    print("📁 Carpeta de outputs:", os.path.abspath(OUTPUT_FOLDER))
    app.run(debug=True, host='0.0.0.0', port=5000)
