"""
Generador de subtítulos automáticos usando Whisper
Transcribe audio y quema subtítulos en los videos con estilos personalizables
"""

import os
import whisper_timestamped as whisper
from moviepy.editor import VideoFileClip, TextClip, CompositeVideoClip
from datetime import datetime
import json

class SubtitleGenerator:
    def __init__(self):
        self.supported_languages = ['es', 'en', 'pt', 'fr', 'de', 'it']
        self.styles = {
            'default': {
                'font': 'Arial-Bold',
                'font_size': 50,
                'color': 'white',
                'stroke_color': 'black',
                'stroke_width': 2,
                'position': ('center', 0.85),  # (x_pos, y_pos relativo)
                'background': False
            },
            'bold': {
                'font': 'Arial-Bold',
                'font_size': 60,
                'color': 'yellow',
                'stroke_color': 'black',
                'stroke_width': 3,
                'position': ('center', 0.80),
                'background': True,
                'background_color': 'rgba(0, 0, 0, 0.7)'
            },
            'neon': {
                'font': 'Arial-Bold',
                'font_size': 55,
                'color': '#00FFFF',
                'stroke_color': '#FF00FF',
                'stroke_width': 2,
                'position': ('center', 0.85),
                'background': False
            },
            'minimal': {
                'font': 'Arial',
                'font_size': 40,
                'color': 'white',
                'stroke_color': 'transparent',
                'stroke_width': 0,
                'position': ('center', 0.90),
                'background': False
            },
            'karaoke': {
                'font': 'Arial-Bold',
                'font_size': 50,
                'color': 'white',
                'stroke_color': 'black',
                'stroke_width': 2,
                'position': ('center', 0.85),
                'background': True,
                'background_color': 'rgba(0, 0, 0, 0.5)',
                'highlight': True
            }
        }
    
    def transcribe(self, video_path, language='es'):
        """
        Transcribir audio de un video usando Whisper
        
        Args:
            video_path (str): Ruta al archivo de video
            language (str): Código de idioma ('es', 'en', etc.)
        
        Returns:
            dict: Transcripción con timestamps
        """
        try:
            # Cargar modelo Whisper (usa el modelo base por defecto)
            model = whisper.load_model("base")
            
            # Transcribir con timestamps
            result = whisper.transcribe(model, video_path, language=language)
            
            # Formatear resultados
            segments = []
            for segment in result['segments']:
                segments.append({
                    'start': segment['start'],
                    'end': segment['end'],
                    'text': segment['text'].strip()
                })
            
            return {
                'success': True,
                'language': language,
                'duration': result.get('duration', 0),
                'segments': segments,
                'full_text': ' '.join([s['text'] for s in segments])
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def generate_and_burn(self, video_path, style='default', language='es', output_folder='outputs'):
        """
        Generar subtítulos y quemarlos en el video
        
        Args:
            video_path (str): Ruta al video
            style (str): Estilo de subtítulos
            language (str): Idioma para transcripción
            output_folder (str): Carpeta para guardar el resultado
        
        Returns:
            dict: Información del video con subtítulos
        """
        try:
            os.makedirs(output_folder, exist_ok=True)
            
            # Transcribir audio
            transcription = self.transcribe(video_path, language)
            
            if not transcription.get('success'):
                return {'success': False, 'error': transcription.get('error', 'Error en transcripción')}
            
            # Cargar video
            clip = VideoFileClip(video_path)
            
            # Obtener configuración de estilo
            style_config = self.styles.get(style, self.styles['default'])
            
            # Crear clips de subtítulos
            subtitle_clips = []
            
            for segment in transcription['segments']:
                # Crear TextClip para cada segmento
                txt_clip = TextClip(
                    segment['text'],
                    font=style_config['font'],
                    fontsize=style_config['font_size'],
                    color=style_config['color'],
                    stroke_color=style_config['stroke_color'],
                    stroke_width=style_config['stroke_width'],
                    size=clip.size[0] * 0.9,  # 90% del ancho del video
                    method='caption',
                    align='center'
                )
                
                # Añadir fondo si está configurado
                if style_config.get('background'):
                    bg_color = style_config.get('background_color', 'rgba(0, 0, 0, 0.7)')
                    # Moviepy no soporta directamente fondos semitransparentes
                    # Se implementará en futuras versiones
                
                # Posicionar subtítulo
                y_pos = int(clip.size[1] * style_config['position'][1])
                txt_clip = txt_clip.set_position(('center', y_pos))
                
                # Establecer duración
                txt_clip = txt_clip.set_start(segment['start']).set_end(segment['end'])
                
                subtitle_clips.append(txt_clip)
            
            # Composicionar video con subtítulos
            final_clip = CompositeVideoClip([clip] + subtitle_clips)
            
            # Guardar video con subtítulos
            output_filename = f"subtitled_{os.path.basename(video_path)}"
            output_path = os.path.join(output_folder, output_filename)
            
            final_clip.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                fps=clip.fps,
                preset='medium',
                bitrate='2000k',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True,
                logger=None
            )
            
            clip.close()
            final_clip.close()
            
            return {
                'success': True,
                'output_path': os.path.abspath(output_path),
                'filename': output_filename,
                'subtitles': transcription['segments'],
                'style': style,
                'language': language,
                'created_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def export_subtitles(self, transcription, output_path, format='srt'):
        """
        Exportar subtítulos a archivo externo
        
        Args:
            transcription (dict): Transcripción con segmentos
            output_path (str): Ruta para guardar el archivo
            format (str): Formato de salida ('srt', 'vtt', 'json')
        
        Returns:
            dict: Resultado de la exportación
        """
        try:
            segments = transcription.get('segments', [])
            
            if format == 'srt':
                content = self._to_srt(segments)
            elif format == 'vtt':
                content = self._to_vtt(segments)
            elif format == 'json':
                content = json.dumps(segments, indent=2, ensure_ascii=False)
            else:
                return {'success': False, 'error': f'Formato no soportado: {format}'}
            
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            return {
                'success': True,
                'path': os.path.abspath(output_path),
                'format': format
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _to_srt(self, segments):
        """Convertir segmentos a formato SRT"""
        srt_content = ""
        
        for i, segment in enumerate(segments, 1):
            start = self._format_time_srt(segment['start'])
            end = self._format_time_srt(segment['end'])
            text = segment['text']
            
            srt_content += f"{i}\n{start} --> {end}\n{text}\n\n"
        
        return srt_content
    
    def _to_vtt(self, segments):
        """Convertir segmentos a formato VTT"""
        vtt_content = "WEBVTT\n\n"
        
        for segment in segments:
            start = self._format_time_vtt(segment['start'])
            end = self._format_time_vtt(segment['end'])
            text = segment['text']
            
            vtt_content += f"{start} --> {end}\n{text}\n\n"
        
        return vtt_content
    
    def _format_time_srt(self, seconds):
        """Formatear tiempo a formato SRT (HH:MM:SS,mmm)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"
    
    def _format_time_vtt(self, seconds):
        """Formatear tiempo a formato VTT (HH:MM:SS.mmm)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{millisecs:03d}"
    
    def get_available_styles(self):
        """Obtener lista de estilos disponibles"""
        return list(self.styles.keys())
