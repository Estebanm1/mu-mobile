// Configuración de la API
const API_BASE_URL = 'http://localhost:5000/api';

// Estado global
let currentVideo = null;
let currentClip = null;
let detectedMoments = [];
let generatedClips = [];

// Inicialización
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    checkServerHealth();
    loadVideos();
});

// Navegación
function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    
    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            
            // Remover clase active de todos
            navItems.forEach(nav => nav.classList.remove('active'));
            
            // Añadir clase active al actual
            item.classList.add('active');
            
            // Mostrar sección correspondiente
            const sectionId = item.dataset.section;
            showSection(sectionId);
        });
    });
}

function showSection(sectionId) {
    // Ocultar todas las secciones
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Mostrar sección seleccionada
    const section = document.getElementById(`${sectionId}Section`);
    if (section) {
        section.classList.add('active');
    }
    
    // Actualizar título
    const titles = {
        import: 'Importar Video desde YouTube',
        analyze: 'Analizar y Generar Clips',
        subtitles: 'Añadir Subtítulos Automáticos',
        publish: 'Publicar en Redes Sociales',
        library: 'Biblioteca de Videos'
    };
    
    document.getElementById('pageTitle').textContent = titles[sectionId] || '';
    
    // Cargar datos si es necesario
    if (sectionId === 'analyze') {
        loadVideoSelect();
    } else if (sectionId === 'subtitles') {
        loadClipSelect();
    } else if (sectionId === 'library') {
        loadLibrary();
    }
}

// Verificar estado del servidor
async function checkServerHealth() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        
        document.getElementById('serverStatus').textContent = 'En línea';
        document.querySelector('.status-dot').style.background = '#10b981';
        
        showToast('Servidor conectado correctamente', 'success');
    } catch (error) {
        document.getElementById('serverStatus').textContent = 'Desconectado';
        document.querySelector('.status-dot').style.background = '#ef4444';
        
        showToast('No se pudo conectar al servidor. Asegúrate de que esté ejecutándose.', 'error');
    }
}

// Importar video desde YouTube
async function importVideo() {
    const urlInput = document.getElementById('youtubeUrl');
    const url = urlInput.value.trim();
    
    if (!url) {
        showToast('Por favor ingresa una URL de YouTube', 'warning');
        return;
    }
    
    // Validar URL de YouTube
    const youtubeRegex = /^(https?:\/\/)?(www\.)?(youtube\.com|youtu\.be)\/.+$/;
    if (!youtubeRegex.test(url)) {
        showToast('URL de YouTube inválida', 'warning');
        return;
    }
    
    // Mostrar progreso
    document.getElementById('importProgress').style.display = 'block';
    
    try {
        const response = await fetch(`${API_BASE_URL}/import`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ url })
        });
        
        const data = await response.json();
        
        if (data.success) {
            currentVideo = data.data;
            showToast(`Video "${data.data.title}" importado exitosamente`, 'success');
            
            // Mostrar resultado
            displayImportResult(data.data);
            
            // Limpiar input
            urlInput.value = '';
            
            // Recargar lista de videos
            loadVideos();
        } else {
            showToast(`Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showToast(`Error de conexión: ${error.message}`, 'error');
    } finally {
        document.getElementById('importProgress').style.display = 'none';
    }
}

function displayImportResult(videoData) {
    const resultDiv = document.getElementById('importResult');
    resultDiv.style.display = 'block';
    
    const duration = formatDuration(videoData.duration);
    
    resultDiv.innerHTML = `
        <div class="video-card">
            <img src="${videoData.thumbnail}" alt="${videoData.title}" class="video-thumbnail" />
            <div class="video-info-card">
                <h4>${videoData.title}</h4>
                <div class="video-meta">
                    <span><i class="fas fa-clock"></i> ${duration}</span>
                    <span><i class="fas fa-user"></i> ${videoData.uploader}</span>
                </div>
                <button class="btn btn-primary" style="margin-top: 1rem; width: 100%;" onclick="showSection('analyze')">
                    <i class="fas fa-magic"></i> Analizar Video
                </button>
            </div>
        </div>
    `;
}

// Cargar lista de videos
async function loadVideos() {
    try {
        const response = await fetch(`${API_BASE_URL}/videos`);
        const data = await response.json();
        
        const videosList = document.getElementById('videosList');
        
        if (data.videos && data.videos.length > 0) {
            videosList.innerHTML = data.videos.map(video => `
                <div class="video-card">
                    <div class="video-info-card">
                        <h4>${video.filename}</h4>
                        <div class="video-meta">
                            <span>${formatFileSize(video.size)}</span>
                            <span>${new Date(video.created).toLocaleDateString()}</span>
                        </div>
                    </div>
                </div>
            `).join('');
        } else {
            videosList.innerHTML = '<p style="color: var(--text-secondary); grid-column: 1/-1; text-align: center;">No hay videos importados aún</p>';
        }
    } catch (error) {
        console.error('Error loading videos:', error);
    }
}

// Cargar select de videos para análisis
async function loadVideoSelect() {
    try {
        const response = await fetch(`${API_BASE_URL}/videos`);
        const data = await response.json();
        
        const select = document.getElementById('videoSelect');
        
        if (data.videos && data.videos.length > 0) {
            select.innerHTML = '<option value="">-- Seleccionar video --</option>' +
                data.videos.map(video => `
                    <option value="${video.path}">${video.filename}</option>
                `).join('');
        } else {
            select.innerHTML = '<option value="">-- No hay videos disponibles --</option>';
        }
    } catch (error) {
        console.error('Error loading video select:', error);
    }
}

// Analizar video
async function analyzeVideo() {
    const videoPath = document.getElementById('videoSelect').value;
    
    if (!videoPath) {
        showToast('Selecciona un video para analizar', 'warning');
        return;
    }
    
    showToast('Analizando video...', 'success');
    
    try {
        const response = await fetch(`${API_BASE_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ video_path: videoPath })
        });
        
        const data = await response.json();
        
        if (data.success) {
            detectedMoments = data.moments;
            displayAnalysisResults(data);
        } else {
            showToast(`Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showToast(`Error de conexión: ${error.message}`, 'error');
    }
}

function displayAnalysisResults(data) {
    const resultsDiv = document.getElementById('analysisResults');
    resultsDiv.style.display = 'block';
    
    // Información del video
    document.getElementById('videoDuration').textContent = formatDuration(data.duration);
    document.getElementById('momentsCount').textContent = data.moments.length;
    
    // Lista de momentos
    const momentsList = document.getElementById('momentsList');
    
    if (data.moments.length > 0) {
        momentsList.innerHTML = data.moments.map((moment, index) => `
            <div class="moment-item" onclick="selectMoment(${index})">
                <div class="moment-time">${formatTime(moment.timestamp)}</div>
                <div class="moment-details">
                    <div class="moment-type">${moment.type.replace('_', ' ')}</div>
                    <div>${moment.description}</div>
                </div>
                <div class="moment-score">
                    <div class="score-bar">
                        <div class="score-fill" style="width: ${moment.virality_score * 100}%"></div>
                    </div>
                    <span>${Math.round(moment.virality_score * 100)}%</span>
                </div>
            </div>
        `).join('');
    } else {
        momentsList.innerHTML = '<p style="text-align: center; color: var(--text-secondary);">No se detectaron momentos virales</p>';
    }
}

function selectMoment(index) {
    showToast(`Momento seleccionado: ${formatTime(detectedMoments[index].timestamp)}`, 'success');
}

// Generar clips
async function generateClips() {
    const videoPath = document.getElementById('videoSelect').value;
    const clipDuration = parseInt(document.getElementById('clipDuration').value) || 30;
    
    if (!videoPath) {
        showToast('Selecciona un video primero', 'warning');
        return;
    }
    
    if (detectedMoments.length === 0) {
        showToast('Primero analiza el video para detectar momentos', 'warning');
        return;
    }
    
    showToast('Generando clips...', 'success');
    
    try {
        const response = await fetch(`${API_BASE_URL}/generate-clips`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                video_path: videoPath,
                moments: detectedMoments,
                clip_duration: clipDuration
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            generatedClips = data.clips;
            displayGeneratedClips(data.clips);
            showToast(`${data.count} clips generados exitosamente`, 'success');
        } else {
            showToast(`Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showToast(`Error de conexión: ${error.message}`, 'error');
    }
}

function displayGeneratedClips(clips) {
    const clipsDiv = document.getElementById('clipsGenerated');
    clipsDiv.style.display = 'grid';
    
    clipsDiv.innerHTML = `
        <h3 style="grid-column: 1/-1; margin-bottom: 1rem;">Clips Generados</h3>
        ${clips.map(clip => `
            <div class="clip-card">
                <div class="video-info-card">
                    <h4>${clip.filename}</h4>
                    <div class="video-meta">
                        <span>Duración: ${clip.duration.toFixed(1)}s</span>
                        <span>Score: ${Math.round(clip.virality_score * 100)}%</span>
                    </div>
                    <button class="btn btn-success" style="margin-top: 0.5rem; width: 100%;" onclick="selectClip('${clip.path}')">
                        <i class="fas fa-check"></i> Usar este clip
                    </button>
                </div>
            </div>
        `).join('')}
    `;
}

function selectClip(clipPath) {
    currentClip = clipPath;
    showToast('Clip seleccionado. Ve a la sección de subtítulos', 'success');
    showSection('subtitles');
    loadClipSelect();
}

// Cargar select de clips
async function loadClipSelect() {
    try {
        const response = await fetch(`${API_BASE_URL}/clips`);
        const data = await response.json();
        
        const select = document.getElementById('clipSelect');
        
        if (data.clips && data.clips.length > 0) {
            select.innerHTML = '<option value="">-- Seleccionar clip --</option>' +
                data.clips.map(clip => `
                    <option value="${clip.path}">${clip.filename}</option>
                `).join('');
        } else {
            select.innerHTML = '<option value="">-- No hay clips disponibles --</option>';
        }
    } catch (error) {
        console.error('Error loading clips:', error);
    }
}

// Añadir subtítulos
async function addSubtitles() {
    const clipPath = document.getElementById('clipSelect').value || currentClip;
    const style = document.getElementById('subtitleStyle').value;
    const language = document.getElementById('subtitleLanguage').value;
    
    if (!clipPath) {
        showToast('Selecciona un clip primero', 'warning');
        return;
    }
    
    document.getElementById('subtitleProgress').style.display = 'block';
    
    try {
        const response = await fetch(`${API_BASE_URL}/add-subtitles`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                clip_path: clipPath,
                style: style,
                language: language
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displaySubtitleResult(data);
            showToast('Subtítulos generados exitosamente', 'success');
        } else {
            showToast(`Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showToast(`Error de conexión: ${error.message}`, 'error');
    } finally {
        document.getElementById('subtitleProgress').style.display = 'none';
    }
}

function displaySubtitleResult(data) {
    const resultDiv = document.getElementById('subtitleResult');
    resultDiv.style.display = 'block';
    
    // Mostrar transcripción
    const previewDiv = document.getElementById('transcriptionPreview');
    
    if (data.subtitles && data.subtitles.length > 0) {
        previewDiv.innerHTML = data.subtitles.map(sub => `
            <div class="transcription-segment">
                <div class="segment-time">${formatTime(sub.start)} - ${formatTime(sub.end)}</div>
                <div class="segment-text">${sub.text}</div>
            </div>
        `).join('');
    }
    
    currentClip = data.output_path;
}

function downloadSubtitledVideo() {
    if (currentClip) {
        const filename = currentClip.split('/').pop();
        window.open(`${API_BASE_URL}/download/${filename}`, '_blank');
        showToast('Descargando video con subtítulos...', 'success');
    }
}

// Publicar video
async function publishVideo() {
    const title = document.getElementById('postTitle').value;
    const description = document.getElementById('postDescription').value;
    const tagsInput = document.getElementById('postTags').value;
    const platforms = Array.from(document.querySelectorAll('input[name="platform"]:checked'))
        .map(cb => cb.value);
    
    if (!title) {
        showToast('Ingresa un título', 'warning');
        return;
    }
    
    if (!currentClip) {
        showToast('Selecciona o genera un clip primero', 'warning');
        return;
    }
    
    if (platforms.length === 0) {
        showToast('Selecciona al menos una plataforma', 'warning');
        return;
    }
    
    const tags = tagsInput.split(',').map(t => t.trim()).filter(t => t);
    
    showToast('Publicando en redes sociales...', 'success');
    
    try {
        const response = await fetch(`${API_BASE_URL}/post`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                clip_path: currentClip,
                platforms: platforms,
                title: title,
                description: description,
                tags: tags
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayPublishResult(data.results);
            showToast('Video publicado exitosamente', 'success');
        } else {
            showToast(`Error: ${data.error}`, 'error');
        }
    } catch (error) {
        showToast(`Error de conexión: ${error.message}`, 'error');
    }
}

function displayPublishResult(results) {
    const resultDiv = document.getElementById('publishResult');
    resultDiv.style.display = 'block';
    
    resultDiv.innerHTML = `
        <h3>Resultado de Publicación</h3>
        ${Object.entries(results).map(([platform, result]) => `
            <div class="info-item" style="margin-bottom: 0.5rem;">
                <div class="label">${platform.toUpperCase()}</div>
                <div class="value" style="font-size: 0.875rem; font-weight: 400;">
                    ${result.success ? '✅ Publicado' : '❌ Error: ' + result.error}
                </div>
            </div>
        `).join('')}
    `;
}

function showScheduleModal() {
    showToast('Función de programación próximamente', 'warning');
}

// Cargar biblioteca
async function loadLibrary() {
    await loadLibraryVideos();
    await loadLibraryClips();
}

async function loadLibraryVideos() {
    try {
        const response = await fetch(`${API_BASE_URL}/videos`);
        const data = await response.json();
        
        const container = document.getElementById('libraryVideos');
        
        if (data.videos && data.videos.length > 0) {
            container.innerHTML = data.videos.map(video => `
                <div class="video-card">
                    <div class="video-info-card">
                        <h4>${video.filename}</h4>
                        <div class="video-meta">
                            <span>${formatFileSize(video.size)}</span>
                            <span>${new Date(video.created).toLocaleDateString()}</span>
                        </div>
                    </div>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p style="color: var(--text-secondary);">No hay videos</p>';
        }
    } catch (error) {
        console.error('Error loading library videos:', error);
    }
}

async function loadLibraryClips() {
    try {
        const response = await fetch(`${API_BASE_URL}/clips`);
        const data = await response.json();
        
        const container = document.getElementById('libraryClips');
        
        if (data.clips && data.clips.length > 0) {
            container.innerHTML = data.clips.map(clip => `
                <div class="clip-card">
                    <div class="video-info-card">
                        <h4>${clip.filename}</h4>
                        <div class="video-meta">
                            <span>${formatFileSize(clip.size)}</span>
                            <span>${new Date(clip.created).toLocaleDateString()}</span>
                        </div>
                    </div>
                </div>
            `).join('');
        } else {
            container.innerHTML = '<p style="color: var(--text-secondary);">No hay clips generados</p>';
        }
    } catch (error) {
        console.error('Error loading library clips:', error);
    }
}

// Tabs de biblioteca
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        
        btn.classList.add('active');
        document.getElementById(`${btn.dataset.tab}Tab`).classList.add('active');
    });
});

// Utilidades
function formatDuration(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
}

function formatTime(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`;
}

function formatFileSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(2) + ' KB';
    if (bytes < 1024 * 1024 * 1024) return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
    return (bytes / (1024 * 1024 * 1024)).toFixed(2) + ' GB';
}

function showToast(message, type = 'success') {
    const container = document.getElementById('toastContainer');
    
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-exclamation-circle',
        warning: 'fa-exclamation-triangle'
    };
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <i class="fas ${icons[type]}"></i>
        <span>${message}</span>
    `;
    
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'slideIn 0.3s ease-out reverse';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function loadVideoInfo() {
    const select = document.getElementById('videoSelect');
    if (select.value) {
        showToast('Video seleccionado listo para analizar', 'success');
    }
}
