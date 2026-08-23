"""
Generador de clips virales a partir de videos
Detecta momentos de alto impacto y crea cortes optimizados para Shorts/Reels
"""

import os
from moviepy.editor import VideoFileClip
from datetime import datetime
import numpy as np

class ClipGenerator:
    def __init__(self):
        self.min_clip_duration = 15  # Duración mínima en segundos
        self.max_clip_duration = 60  # Duración máxima en segundos (para Shorts/Reels)
        self.ideal_clip_duration = 30  # Duración ideal
    
    def analyze_video(self, video_path):
        """
        Analizar video para detectar momentos de alto impacto
        
        Estrategias de detección:
        1. Cambios bruscos en el volumen (risas, gritos, aplausos)
        2. Cambios de escena (transiciones visuales)
        3. Patrones de habla (pausas y énfasis)
        
        Args:
            video_path (str): Ruta al archivo de video
        
        Returns:
            list: Lista de momentos detectados con timestamp y puntuación de viralidad
        """
        try:
            clip = VideoFileClip(video_path)
            duration = clip.duration
            moments = []
            
            # Análisis de audio para detectar picos de energía
            if clip.audio is not None:
                audio_moments = self._analyze_audio_peaks(clip.audio, duration)
                moments.extend(audio_moments)
            
            # Análisis de cambios de escena
            scene_moments = self._detect_scene_changes(clip)
            moments.extend(scene_moments)
            
            # Ordenar por puntuación de viralidad (mayor a menor)
            moments.sort(key=lambda x: x['virality_score'], reverse=True)
            
            # Eliminar momentos duplicados o muy cercanos
            moments = self._remove_duplicate_moments(moments, threshold=5.0)
            
            clip.close()
            
            return moments[:10]  # Retornar top 10 momentos
            
        except Exception as e:
            print(f"Error al analizar video: {e}")
            return []
    
    def _analyze_audio_peaks(self, audio, duration):
        """
        Analizar pista de audio para detectar picos de energía
        
        Los picos de energía suelen indicar:
        - Risas
        - Gritos de emoción
        - Aplausos
        - Música intensa
        """
        moments = []
        sample_rate = audio.fps
        
        try:
            # Obtener array de audio
            audio_array = audio.to_soundarray()
            
            # Si es stereo, convertir a mono
            if len(audio_array.shape) > 1:
                audio_array = audio_array.mean(axis=1)
            
            # Calcular energía en ventanas de 1 segundo
            window_size = int(sample_rate)
            num_windows = len(audio_array) // window_size
            
            energies = []
            for i in range(num_windows):
                start_idx = i * window_size
                end_idx = start_idx + window_size
                window = audio_array[start_idx:end_idx]
                energy = np.sum(np.abs(window) ** 2)
                energies.append(energy)
            
            # Calcular media y desviación estándar
            mean_energy = np.mean(energies)
            std_energy = np.std(energies)
            
            # Detectar picos significativos (> 1.5 desviaciones sobre la media)
            threshold = mean_energy + 1.5 * std_energy
            
            for i, energy in enumerate(energies):
                if energy > threshold:
                    timestamp = i  # En segundos
                    # Calcular puntuación basada en cuánto supera el umbral
                    score = min((energy - mean_energy) / std_energy, 10) / 10
                    
                    moments.append({
                        'timestamp': timestamp,
                        'type': 'audio_peak',
                        'virality_score': score,
                        'description': f'Pico de audio detectado',
                        'duration': min(self.ideal_clip_duration, duration - timestamp)
                    })
            
        except Exception as e:
            print(f"Error en análisis de audio: {e}")
        
        return moments
    
    def _detect_scene_changes(self, clip, threshold=0.3):
        """
        Detectar cambios de escena analizando diferencias entre frames
        
        Args:
            clip: VideoFileClip de moviepy
            threshold: Umbral de diferencia para considerar cambio de escena
        
        Returns:
            list: Momentos donde ocurren cambios de escena
        """
        moments = []
        
        try:
            # Muestrear frames cada 2 segundos
            sample_interval = 2
            duration = clip.duration
            prev_frame = None
            
            for t in np.arange(0, duration, sample_interval):
                try:
                    frame = clip.get_frame(t)
                    
                    if prev_frame is not None:
                        # Calcular diferencia entre frames
                        diff = np.mean(np.abs(frame.astype(float) - prev_frame.astype(float)))
                        max_diff = np.max(np.abs(frame.astype(float) - prev_frame.astype(float)))
                        
                        # Normalizar diferencia
                        normalized_diff = diff / 255.0
                        
                        if normalized_diff > threshold:
                            moments.append({
                                'timestamp': t,
                                'type': 'scene_change',
                                'virality_score': min(normalized_diff, 1.0),
                                'description': f'Cambio de escena detectado',
                                'duration': min(self.ideal_clip_duration, duration - t)
                            })
                    
                    prev_frame = frame
                    
                except Exception:
                    continue
                    
        except Exception as e:
            print(f"Error en detección de escenas: {e}")
        
        return moments
    
    def _remove_duplicate_moments(self, moments, threshold=5.0):
        """
        Eliminar momentos que están muy cerca en el tiempo
        
        Args:
            moments (list): Lista de momentos
            threshold (float): Distancia mínima en segundos entre momentos
        
        Returns:
            list: Momentos filtrados
        """
        if not moments:
            return []
        
        filtered = [moments[0]]
        
        for moment in moments[1:]:
            # Verificar si está lejos enough del último momento agregado
            if abs(moment['timestamp'] - filtered[-1]['timestamp']) >= threshold:
                filtered.append(moment)
            else:
                # Si está cerca, mantener el que tenga mayor puntuación
                if moment['virality_score'] > filtered[-1]['virality_score']:
                    filtered[-1] = moment
        
        return filtered
    
    def create_clips(self, video_path, moments, clip_duration=30, output_folder='outputs'):
        """
        Crear clips a partir de los momentos detectados
        
        Args:
            video_path (str): Ruta al video original
            moments (list): Lista de momentos detectados
            clip_duration (int): Duración de cada clip en segundos
            output_folder (str): Carpeta para guardar los clips
        
        Returns:
            list: Lista de rutas a los clips generados
        """
        try:
            os.makedirs(output_folder, exist_ok=True)
            clip = VideoFileClip(video_path)
            generated_clips = []
            
            for i, moment in enumerate(moments[:5]):  # Generar máximo 5 clips
                start_time = moment['timestamp']
                end_time = min(start_time + clip_duration, clip.duration)
                
                # Ajustar si el clip sería muy corto
                if end_time - start_time < self.min_clip_duration:
                    continue
                
                # Extraer subclip
                subclip = clip.subclip(start_time, end_time)
                
                # Redimensionar a formato vertical (9:16) para Shorts/Reels
                subclip = self._convert_to_vertical(subclip)
                
                # Guardar clip
                output_filename = f"clip_{i+1}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
                output_path = os.path.join(output_folder, output_filename)
                
                # Escribir archivo con configuración optimizada
                subclip.write_videofile(
                    output_path,
                    codec='libx264',
                    audio_codec='aac',
                    fps=30,
                    preset='medium',
                    bitrate='2000k',
                    temp_audiofile='temp-audio.m4a',
                    remove_temp=True,
                    logger=None  # Silenciar logs de moviepy
                )
                
                generated_clips.append({
                    'filename': output_filename,
                    'path': os.path.abspath(output_path),
                    'start_time': start_time,
                    'end_time': end_time,
                    'duration': end_time - start_time,
                    'virality_score': moment['virality_score'],
                    'type': moment['type'],
                    'created_at': datetime.now().isoformat()
                })
                
                subclip.close()
            
            clip.close()
            return generated_clips
            
        except Exception as e:
            print(f"Error al generar clips: {e}")
            return []
    
    def _convert_to_vertical(self, clip, target_width=1080, target_height=1920):
        """
        Convertir clip a formato vertical (9:16) para Shorts/Reels/TikTok
        
        Estrategia:
        1. Escalar el video para que coincida con el ancho objetivo
        2. Recortar el centro para obtener la relación de aspecto 9:16
        """
        try:
            # Relación de aspecto objetivo
            target_ratio = target_width / target_height
            current_ratio = clip.size[0] / clip.size[1]
            
            if current_ratio > target_ratio:
                # Video más ancho que alto: escalar por altura y recortar lados
                new_height = target_height
                new_width = int(clip.size[0] * (target_height / clip.size[1]))
                resized = clip.resize(height=new_height)
                
                # Recortar centro
                x_center = new_width // 2
                x1 = x_center - target_width // 2
                x2 = x_center + target_width // 2
                cropped = resized.crop(x1=x1, y1=0, x2=x2, y2=target_height)
            else:
                # Video más alto que ancho: escalar por ancho y recortar arriba/abajo
                new_width = target_width
                new_height = int(clip.size[1] * (target_width / clip.size[0]))
                resized = clip.resize(width=new_width)
                
                # Recortar centro
                y_center = new_height // 2
                y1 = y_center - target_height // 2
                y2 = y_center + target_height // 2
                cropped = resized.crop(x1=0, y1=y1, x2=target_width, y2=y2)
            
            return cropped
            
        except Exception as e:
            print(f"Error al convertir a vertical: {e}")
            return clip
    
    def create_manual_clip(self, video_path, start_time, end_time, output_folder='outputs'):
        """
        Crear un clip manual con timestamps específicos
        
        Args:
            video_path (str): Ruta al video original
            start_time (float): Tiempo de inicio en segundos
            end_time (float): Tiempo de fin en segundos
            output_folder (str): Carpeta para guardar el clip
        
        Returns:
            dict: Información del clip generado
        """
        try:
            os.makedirs(output_folder, exist_ok=True)
            clip = VideoFileClip(video_path)
            
            # Validar tiempos
            if start_time < 0 or end_time > clip.duration or start_time >= end_time:
                return {'success': False, 'error': 'Tiempos inválidos'}
            
            # Extraer subclip
            subclip = clip.subclip(start_time, end_time)
            
            # Convertir a vertical
            subclip = self._convert_to_vertical(subclip)
            
            # Guardar
            output_filename = f"manual_clip_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
            output_path = os.path.join(output_folder, output_filename)
            
            subclip.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                fps=30,
                preset='medium',
                bitrate='2000k',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True,
                logger=None
            )
            
            clip.close()
            subclip.close()
            
            return {
                'success': True,
                'filename': output_filename,
                'path': os.path.abspath(output_path),
                'duration': end_time - start_time,
                'created_at': datetime.now().isoformat()
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
