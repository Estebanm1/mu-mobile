"""
Servicio de descarga de videos desde YouTube
Utiliza yt-dlp para descargar videos en alta calidad
"""

import yt_dlp
import os
from datetime import datetime

class YouTubeDownloader:
    def __init__(self, download_folder='uploads'):
        self.download_folder = download_folder
        os.makedirs(download_folder, exist_ok=True)
    
    def download(self, url, quality='best'):
        """
        Descargar video desde YouTube
        
        Args:
            url (str): URL del video de YouTube
            quality (str): Calidad del video ('best', '1080p', '720p', etc.)
        
        Returns:
            dict: Información del video descargado
        """
        try:
            # Configuración de yt-dlp
            ydl_opts = {
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
                'outtmpl': os.path.join(self.download_folder, '%(title)s.%(ext)s'),
                'merge_output_format': 'mp4',
                'noplaylist': True,  # Solo descargar el video, no la playlist
                'quiet': True,
                'no_warnings': True,
            }
            
            # Ajustar calidad si se especifica
            if quality != 'best':
                ydl_opts['format'] = f'bestvideo[height<={quality}]+bestaudio/best[height<={quality}]/best'
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # Obtener información del video
                info = ydl.extract_info(url, download=True)
                
                # Construir ruta del archivo
                filename = ydl.prepare_filename(info)
                filename = filename.replace('.webm', '.mp4').replace('.mkv', '.mp4')
                
                # Si el archivo no existe con esa extensión, buscar variantes
                if not os.path.exists(filename):
                    for ext in ['.mp4', '.mkv', '.webm', '.avi']:
                        alt_filename = filename.rsplit('.', 1)[0] + ext
                        if os.path.exists(alt_filename):
                            filename = alt_filename
                            break
                
                return {
                    'success': True,
                    'filename': os.path.basename(filename),
                    'path': os.path.abspath(filename),
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'thumbnail': info.get('thumbnail', ''),
                    'uploader': info.get('uploader', 'Unknown'),
                    'view_count': info.get('view_count', 0),
                    'upload_date': info.get('upload_date', ''),
                    'description': info.get('description', '')[:500] if info.get('description') else '',
                    'downloaded_at': datetime.now().isoformat()
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'url': url
            }
    
    def get_video_info(self, url):
        """
        Obtener información del video sin descargarlo
        
        Args:
            url (str): URL del video de YouTube
        
        Returns:
            dict: Información del video
        """
        try:
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                
                return {
                    'success': True,
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'thumbnail': info.get('thumbnail', ''),
                    'uploader': info.get('uploader', 'Unknown'),
                    'view_count': info.get('view_count', 0),
                    'upload_date': info.get('upload_date', ''),
                    'description': info.get('description', '')[:500] if info.get('description') else '',
                    'formats': [
                        {
                            'format_id': f.get('format_id', ''),
                            'resolution': f.get('resolution', 'N/A'),
                            'filesize': f.get('filesize', 0)
                        }
                        for f in info.get('formats', [])[-5:]  # Últimos 5 formatos
                    ]
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def download_audio_only(self, url):
        """
        Descargar solo el audio del video
        
        Args:
            url (str): URL del video de YouTube
        
        Returns:
            dict: Información del archivo de audio
        """
        try:
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': os.path.join(self.download_folder, '%(title)s.%(ext)s'),
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info).rsplit('.', 1)[0] + '.mp3'
                
                return {
                    'success': True,
                    'filename': os.path.basename(filename),
                    'path': os.path.abspath(filename),
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'downloaded_at': datetime.now().isoformat()
                }
                
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
