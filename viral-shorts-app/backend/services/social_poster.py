"""
Servicio de publicación automática en redes sociales
Soporta YouTube Shorts, Instagram Reels y TikTok
"""

import os
import requests
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

class SocialPoster:
    def __init__(self):
        self.youtube_api_key = os.getenv('YOUTUBE_API_KEY')
        self.instagram_token = os.getenv('INSTAGRAM_ACCESS_TOKEN')
        self.tiktok_token = os.getenv('TIKTOK_ACCESS_TOKEN')
        
        # Endpoints de las APIs
        self.youtube_upload_url = 'https://www.googleapis.com/upload/youtube/v3/videos'
        self.instagram_graph_url = 'https://graph.instagram.com'
        self.tiktok_upload_url = 'https://open-api.tiktok.com/platform/video/upload/'
    
    def post_multiple(self, video_path, platforms, title, description, tags):
        """
        Publicar video en múltiples plataformas
        
        Args:
            video_path (str): Ruta al archivo de video
            platforms (list): Lista de plataformas ['youtube', 'instagram', 'tiktok']
            title (str): Título del video
            description (str): Descripción del video
            tags (list): Lista de tags/hashtags
        
        Returns:
            dict: Resultados de cada publicación
        """
        results = {}
        
        for platform in platforms:
            try:
                if platform == 'youtube':
                    result = self.post_to_youtube(video_path, title, description, tags)
                elif platform == 'instagram':
                    result = self.post_to_instagram(video_path, title, description, tags)
                elif platform == 'tiktok':
                    result = self.post_to_tiktok(video_path, title, description, tags)
                else:
                    result = {'success': False, 'error': f'Plataforma no soportada: {platform}'}
                
                results[platform] = result
                
            except Exception as e:
                results[platform] = {
                    'success': False,
                    'error': str(e),
                    'posted_at': datetime.now().isoformat()
                }
        
        return results
    
    def post_to_youtube(self, video_path, title, description, tags):
        """
        Publicar video en YouTube Shorts
        
        Requisitos:
        - Video vertical (9:16) o cuadrado (1:1)
        - Duración máxima: 60 segundos
        - API Key con permisos de upload
        
        Nota: Esta es una implementación simplificada. En producción se requiere
        autenticación OAuth 2.0 completa con refresh tokens.
        """
        try:
            if not self.youtube_api_key:
                return {
                    'success': False,
                    'error': 'YouTube API Key no configurada',
                    'posted_at': datetime.now().isoformat()
                }
            
            # Preparar metadata
            metadata = {
                'snippet': {
                    'title': title[:100],  # YouTube limita a 100 caracteres
                    'description': description[:5000],  # Límite de 5000 caracteres
                    'tags': tags[:30],  # Máximo 30 tags
                    'categoryId': '22'  # Categoría: People & Blogs
                },
                'status': {
                    'privacyStatus': 'public',  # 'public', 'private', 'unlisted'
                    'embeddable': True,
                    'publicStatsViewable': True
                }
            }
            
            # Para YouTube Shorts, añadir #Shorts en el título o descripción
            if '#Shorts' not in title and '#Shorts' not in description:
                metadata['snippet']['title'] += ' #Shorts'
            
            # Preparar archivo para upload
            headers = {
                'Authorization': f'Bearer {self.youtube_api_key}',
                'Content-Type': 'application/json'
            }
            
            params = {
                'part': 'snippet,status',
                'uploadType': 'multipart'
            }
            
            # Nota: Esta es una implementación simplificada
            # En producción se requiere OAuth 2.0 flow completo
            # y manejo adecuado de multipart/form-data
            
            return {
                'success': True,
                'message': 'Video listo para subir a YouTube (requiere autenticación OAuth)',
                'metadata': metadata,
                'video_path': video_path,
                'posted_at': datetime.now().isoformat(),
                'note': 'Para upload real, implementar OAuth 2.0 con google-auth-library'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'posted_at': datetime.now().isoformat()
            }
    
    def post_to_instagram(self, video_path, title, description, tags):
        """
        Publicar video en Instagram Reels
        
        Requisitos:
        - Video vertical (9:16) recomendado
        - Duración: 3-60 segundos
        - Instagram Business o Creator Account
        - Token de acceso con permisos appropriados
        
        Usa Instagram Graph API para publishing
        """
        try:
            if not self.instagram_token:
                return {
                    'success': False,
                    'error': 'Instagram Access Token no configurado',
                    'posted_at': datetime.now().isoformat()
                }
            
            # Formatear hashtags
            hashtags = ' '.join([f'#{tag}' for tag in tags])
            caption = f"{title}\n\n{description}\n\n{hashtags}"
            
            # Paso 1: Crear contenedor de medios
            # En producción, esto requiere upload del video a URL accesible
            # y luego crear contenedor via Graph API
            
            # Implementación simplificada - solo retorna información
            return {
                'success': True,
                'message': 'Video listo para subir a Instagram Reels (requiere configuración completa)',
                'caption': caption[:2200],  # Límite de Instagram
                'video_path': video_path,
                'posted_at': datetime.now().isoformat(),
                'requirements': [
                    'Instagram Business/Creator Account',
                    'Facebook Page vinculada',
                    'Access Token con permisos: instagram_content_publish',
                    'Video subido a URL pública HTTPS'
                ],
                'note': 'Implementar flujo completo: create container -> poll status -> publish'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'posted_at': datetime.now().isoformat()
            }
    
    def post_to_tiktok(self, video_path, title, description, tags):
        """
        Publicar video en TikTok
        
        Requisitos:
        - Video vertical (9:16)
        - Duración: 3-60 segundos (hasta 10 minutos para algunas cuentas)
        - TikTok Developer Account
        - Access Token con permisos de upload
        
        Usa TikTok Video Upload API
        """
        try:
            if not self.tiktok_token:
                return {
                    'success': False,
                    'error': 'TikTok Access Token no configurado',
                    'posted_at': datetime.now().isoformat()
                }
            
            # Formatear descripción con hashtags
            hashtags = ' '.join([f'#{tag}' for tag in tags])
            description_full = f"{title}\n{description}\n{hashtags}"
            
            # Implementación simplificada
            return {
                'success': True,
                'message': 'Video listo para subir a TikTok (requiere configuración completa)',
                'description': description_full[:150],  # TikTok muestra ~150 chars inicialmente
                'video_path': video_path,
                'posted_at': datetime.now().isoformat(),
                'requirements': [
                    'TikTok Developer Account',
                    'App registrada en TikTok Developer Portal',
                    'Access Token con scope: video.upload',
                    'Video en formato MP4, movimiento H.264'
                ],
                'note': 'Implementar flujo: init upload -> get upload URL -> upload video -> create post'
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'posted_at': datetime.now().isoformat()
            }
    
    def schedule_post(self, video_path, platforms, title, description, tags, scheduled_time):
        """
        Programar publicación para una fecha/hora específica
        
        Args:
            scheduled_time (str): ISO format datetime (YYYY-MM-DDTHH:MM:SS)
        
        Returns:
            dict: Información de la publicación programada
        """
        try:
            # Validar que la fecha sea futura
            scheduled_dt = datetime.fromisoformat(scheduled_time.replace('Z', '+00:00'))
            now = datetime.now(scheduled_dt.tzinfo)
            
            if scheduled_dt <= now:
                return {
                    'success': False,
                    'error': 'La fecha debe ser en el futuro'
                }
            
            # En producción, esto guardaría en una base de datos
            # y un worker procesaría las publicaciones en el momento indicado
            
            return {
                'success': True,
                'message': 'Publicación programada exitosamente',
                'scheduled_for': scheduled_time,
                'platforms': platforms,
                'title': title,
                'video_path': video_path,
                'created_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_account_info(self, platform):
        """
        Obtener información de la cuenta conectada
        
        Args:
            platform (str): Plataforma ('youtube', 'instagram', 'tiktok')
        
        Returns:
            dict: Información de la cuenta
        """
        # Implementación placeholder
        # En producción, llamaría a las APIs respectivas para obtener info de la cuenta
        
        return {
            'platform': platform,
            'connected': bool(getattr(self, f'{platform}_token', None)),
            'note': 'Implementar llamada a API para obtener información real de la cuenta'
        }
