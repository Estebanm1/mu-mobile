#!/usr/bin/env python3
"""
Script para crear iconos PNG básicos usando solo Python estándar
Genera iconos simples para la extensión
"""

import struct
import zlib

def create_png(width, height, color_rgb):
    """Crear un PNG simple con un color sólido y un símbolo blanco"""
    
    def png_chunk(chunk_type, data):
        chunk_len = struct.pack('>I', len(data))
        chunk_crc = struct.pack('>I', zlib.crc32(chunk_type + data) & 0xffffffff)
        return chunk_len + chunk_type + data + chunk_crc
    
    # Signature PNG
    signature = b'\x89PNG\r\n\x1a\n'
    
    # IHDR chunk
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)
    ihdr = png_chunk(b'IHDR', ihdr_data)
    
    # IDAT chunk (image data)
    raw_data = b''
    for y in range(height):
        raw_data += b'\x00'  # Filter byte
        for x in range(width):
            # Calcular distancia del centro
            cx, cy = width // 2, height // 2
            dist = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
            max_dist = min(width, height) // 2 - 2
            
            if dist <= max_dist:
                # Círculo verde (color de WhatsApp)
                raw_data += bytes(color_rgb)
            else:
                # Fondo transparente
                raw_data += bytes([0, 0, 0])
    
    compressed = zlib.compress(raw_data, 9)
    idat = png_chunk(b'IDAT', compressed)
    
    # IEND chunk
    iend = png_chunk(b'IEND', b'')
    
    return signature + ihdr + idat + iend

# Crear iconos de diferentes tamaños
colors = [37, 211, 102]  # Verde WhatsApp #25D366

for size in [16, 48, 128]:
    png_data = create_png(size, size, colors)
    with open(f'icon{size}.png', 'wb') as f:
        f.write(png_data)
    print(f'Icono {size}x{size} creado')

print('Todos los iconos generados exitosamente')
