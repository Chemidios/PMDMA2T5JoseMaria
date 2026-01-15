#!/usr/bin/env python3
"""
Generador de archivos de sonido WAV para el videojuego
Ejecutar: python generate_sounds.py
"""

import wave
import math
import os

def create_sine_wave(frequency, duration, sample_rate=22050, amplitude=0.3):
    """Genera una onda sinusoidal"""
    frames = int(sample_rate * duration)
    samples = []
    
    for i in range(frames):
        value = int(amplitude * 32767 * math.sin(2.0 * math.pi * frequency * i / sample_rate))
        samples.append(value)
    
    return samples

def save_wav_file(filename, frequency, duration, sample_rate=22050):
    """Guarda un archivo WAV con una onda sinusoidal"""
    samples = create_sine_wave(frequency, duration, sample_rate)
    
    with wave.open(filename, 'wb') as wav_file:
        # Parámetros: canales (1=mono), sample_width (2=16bits), framerate, nframes, compression (1=PCM)
        wav_file.setnchannels(1)  # Mono
        wav_file.setsampwidth(2)  # 16 bits
        wav_file.setframerate(sample_rate)
        
        # Convertir muestras a bytes
        import array
        frame_data = array.array('h', samples)
        wav_file.writeframesraw(frame_data.tobytes())
    
    print(f"✅ Creado: {filename} ({frequency}Hz, {duration}s)")

def main():
    print("🎵 Generando archivos de sonido para el videojuego...")
    
    # Crear sonidos
    save_wav_file("coin_sound.wav", frequency=800, duration=0.15)      # Sonido agudo para moneda
    save_wav_file("hit_sound.wav", frequency=200, duration=0.15)       # Sonido grave para enemigo
    save_wav_file("powerup_sound.wav", frequency=600, duration=0.15)   # Sonido medio para power-up
    
    print("\n✨ ¡Sonidos generados exitosamente!")
    print("   Los archivos están listos para usar en el videojuego")

if __name__ == "__main__":
    main()
