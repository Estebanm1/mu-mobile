"""
Utilidades para procesamiento de video
Funciones helper para operaciones comunes con videos
"""

import os
from moviepy.editor import VideoFileClip
from datetime import timedelta

class VideoUtils:
    @staticmethod
    def get_duration(video_path):
        """
        Obtener duración del video en segundos
        
        Args:
            video_path (str): Ruta al archivo de video
        
        Returns:
            float: Duración en segundos
        """
        try:
            clip = VideoFileClip(video_path)
            duration = clip.duration
            clip.close()
            return duration
        except Exception as e:
            print(f"Error al obtener duración: {e}")
            return 0
    
    @staticmethod
    def format_duration(seconds):
        """
        Formatear duración de segundos a formato legible (HH:MM:SS)
        
        Args:
            seconds (float): Duración en segundos
        
        Returns:
            str: Duración formateada
        """
        return str(timedelta(seconds=int(seconds)))
    
    @staticmethod
    def get_resolution(video_path):
        """
        Obtener resolución del video
        
        Args:
            video_path (str): Ruta al archivo de video
        
        Returns:
            tuple: (ancho, alto) en píxeles
        """
        try:
            clip = VideoFileClip(video_path)
            resolution = clip.size
            clip.close()
            return resolution
        except Exception as e:
            print(f"Error al obtener resolución: {e}")
            return (0, 0)
    
    @staticmethod
    def get_aspect_ratio(video_path):
        """
        Calcular relación de aspecto del video
        
        Returns:
            float: Relación de aspecto (ancho/alto)
        """
        try:
            width, height = VideoUtils.get_resolution(video_path)
            if height == 0:
                return 0
            return width / height
        except Exception:
            return 0
    
    @staticmethod
    def is_vertical(video_path):
        """
        Verificar si el video es vertical (relación 9:16 o similar)
        
        Returns:
            bool: True si es vertical
        """
        ratio = VideoUtils.get_aspect_ratio(video_path)
        # Vertical si el alto es mayor que el ancho (ratio < 1)
        return ratio < 1
    
    @staticmethod
    def get_file_size(file_path):
        """
        Obtener tamaño del archivo en bytes
        
        Args:
            file_path (str): Ruta al archivo
        
        Returns:
            int: Tamaño en bytes
        """
        try:
            return os.path.getsize(file_path)
        except Exception:
            return 0
    
    @staticmethod
    def format_file_size(bytes_size):
        """
        Formatear tamaño de archivo a formato legible (KB, MB, GB)
        
        Args:
            bytes_size (int): Tamaño en bytes
        
        Returns:
            str: Tamaño formateado
        """
        for unit in ['B', 'KB', 'MB', 'GB']:
            if bytes_size < 1024.0:
                return f"{bytes_size:.2f} {unit}"
            bytes_size /= 1024.0
        return f"{bytes_size:.2f} TB"
    
    @staticmethod
    def extract_thumbnail(video_path, timestamp=0, output_path=None):
        """
        Extraer un frame del video como thumbnail
        
        Args:
            video_path (str): Ruta al video
            timestamp (float): Tiempo en segundos para extraer el frame
            output_path (str): Ruta para guardar el thumbnail
        
        Returns:
            dict: Información del thumbnail
        """
        try:
            from moviepy.editor import VideoFileClip
            
            clip = VideoFileClip(video_path)
            
            # Ajustar timestamp si está fuera de rango
            timestamp = max(0, min(timestamp, clip.duration))
            
            # Extraer frame
            frame = clip.get_frame(timestamp)
            
            # Guardar como imagen
            if output_path is None:
                output_path = os.path.splitext(video_path)[0] + '_thumbnail.jpg'
            
            from PIL import Image
            img = Image.fromarray(frame)
            img.save(output_path, 'JPEG', quality=85)
            
            clip.close()
            
            return {
                'success': True,
                'path': os.path.abspath(output_path),
                'timestamp': timestamp,
                'resolution': img.size
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def validate_video(video_path):
        """
        Validar que un archivo de video sea procesable
        
        Args:
            video_path (str): Ruta al video
        
        Returns:
            dict: Resultado de la validación
        """
        try:
            if not os.path.exists(video_path):
                return {'valid': False, 'error': 'Archivo no encontrado'}
            
            if not os.path.isfile(video_path):
                return {'valid': False, 'error': 'No es un archivo'}
            
            # Verificar extensión
            valid_extensions = ['.mp4', '.mkv', '.avi', '.mov', '.webm', '.flv']
            ext = os.path.splitext(video_path)[1].lower()
            if ext not in valid_extensions:
                return {'valid': False, 'error': f'Extensión no soportada: {ext}'}
            
            # Intentar cargar el video
            clip = VideoFileClip(video_path)
            
            duration = clip.duration
            resolution = clip.size
            
            clip.close()
            
            # Validaciones adicionales
            if duration <= 0:
                return {'valid': False, 'error': 'Duración inválida'}
            
            if duration > 3600:  # Más de 1 hora
                return {
                    'valid': True,
                    'warning': 'Video muy largo (>1 hora)',
                    'duration': duration,
                    'resolution': resolution
                }
            
            return {
                'valid': True,
                'duration': duration,
                'resolution': resolution,
                'formatted_duration': VideoUtils.format_duration(duration),
                'file_size': VideoUtils.format_file_size(VideoUtils.get_file_size(video_path))
            }
            
        except Exception as e:
            return {'valid': False, 'error': str(e)}
    
    @staticmethod
    def optimize_for_platform(video_path, platform='youtube'):
        """
        Obtener configuración óptima para cada plataforma
        
        Args:
            platform (str): Plataforma objetivo
        
        Returns:
            dict: Configuración recomendada
        """
        configs = {
            'youtube': {
                'max_duration': 60,  # Shorts
                'resolution': (1080, 1920),
                'aspect_ratio': '9:16',
                'max_file_size': '256 MB',
                'codec': 'H.264',
                'audio_codec': 'AAC',
                'fps': 30,
                'bitrate': '2000k'
            },
            'instagram': {
                'max_duration': 60,  # Reels
                'resolution': (1080, 1920),
                'aspect_ratio': '9:16',
                'max_file_size': '4 GB',
                'codec': 'H.264',
                'audio_codec': 'AAC',
                'fps': 30,
                'bitrate': '3500k'
            },
            'tiktok': {
                'max_duration': 60,  # estándar, puede ser hasta 10 min
                'resolution': (1080, 1920),
                'aspect_ratio': '9:16',
                'max_file_size': '287.6 MB (iOS) / 75 MB (Android)',
                'codec': 'H.264',
                'audio_codec': 'AAC',
                'fps': 30,
                'bitrate': '2500k'
            }
        }
        
        return configs.get(platform, configs['youtube'])
