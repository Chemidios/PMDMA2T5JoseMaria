"""
VIDEOJUEGO: RECOGE LAS MONEDAS
Alumno: Tu Nombre Aquí
Asignatura: PMDM (Programación Multimedia)

REQUISITOS CUMPLIDOS:
✅ Ventana completa (fullscreen)
✅ Título con nombre del alumno
✅ Salida ordenada con pygame.quit()
✅ Sistema de sonidos
✅ Sistema de puntuación con multiplicadores
✅ Originalidad: Enemigos, power-ups, efectos visuales, múltiples niveles
"""

import pygame
import random
import sys
import math
import os

# ========== INICIALIZACIÓN TEMPRANA ==========
pygame.init()

# ========== CONFIGURACIÓN ==========
ALUMNO_NOMBRE = "Jose María de Puelles Gutiérrez"  # CAMBIAR CON TU NOMBRE

# Obtener dimensiones de pantalla completa
infoObject = pygame.display.Info()
PANTALLA_ANCHO = infoObject.current_w
PANTALLA_ALTO = infoObject.current_h

FPS = 60
COLOR_FONDO = (15, 15, 35)
COLOR_JUGADOR = (70, 180, 255)
COLOR_MONEDA = (255, 220, 60)
COLOR_ENEMIGO = (255, 80, 80)
COLOR_POWER_UP = (100, 255, 150)


# ========== CLASE: GESTOR DE SONIDOS ==========
class SoundManager:
    """Gestiona carga y reproducción de sonidos de forma segura"""
    
    def __init__(self):
        self.sounds = {}
        self.enabled = True
        try:
            pygame.mixer.init()
        except pygame.error:
            self.enabled = False
            print("⚠ Sonido desactivado (mixer no disponible)")

    def load(self, nombre, ruta):
        """Carga un sonido desde archivo"""
        if not self.enabled:
            return
        try:
            if os.path.exists(ruta):
                self.sounds[nombre] = pygame.mixer.Sound(ruta)
            else:
                # Crear sonido de fallback usando generador simple
                self._create_fallback_sound(nombre)
        except Exception as e:
            print(f"⚠ Error cargando sonido {nombre}: {e}")
            self._create_fallback_sound(nombre)

    def _create_fallback_sound(self, nombre):
        """Crea sonidos simples usando síntesis de tonos (sin NumPy)"""
        try:
            # Parámetros de síntesis
            sample_rate = 22050
            duration = 0.15  # segundos
            
            # Diferentes frecuencias para diferentes sonidos
            if nombre == "moneda":
                frequency = 800  # Sonido agudo para moneda
            elif nombre == "enemigo":
                frequency = 200  # Sonido grave para enemigo
            else:  # powerup
                frequency = 600  # Sonido medio para power-up
            
            # Generar muestras de audio
            frames = int(sample_rate * duration)
            arr = []
            
            for i in range(frames):
                # Generar onda sinusoidal
                value = int(32767 * 0.3 * __import__('math').sin(2.0 * 3.14159 * frequency * i / sample_rate))
                arr.extend([value, value])  # Estéreo
            
            # Convertir a array de bytes
            import array
            sound_array = array.array('h', arr)
            
            # Crear sonido Pygame
            sound = pygame.sndarray.make_sound(sound_array)
            self.sounds[nombre] = sound
            print(f"✅ Sonido '{nombre}' generado (síntesis)")
        except Exception as e:
            print(f"⚠ No se pudo crear sonido fallback '{nombre}': {e}")

    def play(self, nombre):
        """Reproduce un sonido si existe"""
        if not self.enabled:
            return
        try:
            if nombre in self.sounds:
                self.sounds[nombre].play()
        except:
            pass


# ========== CLASE: JUGADOR ==========
class Jugador:
    """Representa al jugador controlable"""
    
    def __init__(self, x, y, size=40, speed=6):
        self.rect = pygame.Rect(x, y, size, size)
        self.speed = speed
        self.velocidad_x = 0
        self.velocidad_y = 0
        self.frame = 0
        self.contador_animacion = 0
        
        # Cargar sprite sheet del player
        self.frames = []
        try:
            sheet = pygame.image.load("assets/player.png")
            # Extraer frames (asume 4 columnas)
            sheet_width = sheet.get_width()
            sheet_height = sheet.get_height()
            frame_width = sheet_width // 4
            frame_height = sheet_height
            
            # Extraer 4 frames horizontales
            for i in range(4):
                frame = sheet.subsurface(
                    pygame.Rect(i * frame_width, 0, frame_width, frame_height)
                )
                frame = pygame.transform.scale(frame, (size, size))
                self.frames.append(frame)
        except:
            try:
                sheet = pygame.image.load("assets/player.jpg")
                sheet_width = sheet.get_width()
                sheet_height = sheet.get_height()
                frame_width = sheet_width // 4
                frame_height = sheet_height
                
                for i in range(4):
                    frame = sheet.subsurface(
                        pygame.Rect(i * frame_width, 0, frame_width, frame_height)
                    )
                    frame = pygame.transform.scale(frame, (size, size))
                    self.frames.append(frame)
            except:
                self.frames = []

    def manejar_entrada(self):
        """Procesa entrada del teclado"""
        keys = pygame.key.get_pressed()
        
        self.velocidad_x = 0
        self.velocidad_y = 0
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.velocidad_x = -self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.velocidad_x = self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            self.velocidad_y = -self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            self.velocidad_y = self.speed

    def actualizar(self, ancho, alto):
        """Actualiza posición y colisiones con bordes"""
        self.rect.x += self.velocidad_x
        self.rect.y += self.velocidad_y
        
        # Límites de pantalla
        self.rect.x = max(0, min(ancho - self.rect.width, self.rect.x))
        self.rect.y = max(0, min(alto - self.rect.height, self.rect.y))

    def dibujar(self, pantalla):
        """Dibuja el jugador con sprite o fallback"""
        if self.frames and len(self.frames) > 0:
            pantalla.blit(self.frames[self.frame], self.rect)
        else:
            # Fallback: dibujar rectángulo
            pygame.draw.rect(pantalla, COLOR_JUGADOR, self.rect)
            pygame.draw.rect(pantalla, (150, 220, 255), self.rect, 3)

    def obtener_centro(self):
        """Retorna el centro del rectángulo"""
        return (self.rect.centerx, self.rect.centery)


# ========== CLASE: MONEDA ==========
class Moneda:
    """Representa una moneda a recoger"""
    
    def __init__(self, ancho, alto, radio=12):
        self.radio = radio
        self.ancho = ancho
        self.alto = alto
        self.reaparicion_tiempo = 0
        self.puede_reaparecer = True
        
        # Cargar sprite de moneda
        self.imagen = None
        self.rect = None
        try:
            self.imagen = pygame.image.load("assets/coin.png")
            self.imagen = pygame.transform.scale(self.imagen, (radio * 2, radio * 2))
            self.rect = self.imagen.get_rect()
        except:
            # Fallback si no existe imagen
            self.imagen = None
        
        self.respawnear()

    def respawnear(self):
        """Coloca la moneda en posición aleatoria"""
        self.x = random.randint(self.radio, self.ancho - self.radio)
        self.y = random.randint(self.radio, self.alto - self.radio)
        self.puede_reaparecer = True
        if self.rect:
            self.rect.center = (self.x, self.y)

    def obtener_rect(self):
        """Retorna rect para colisiones"""
        if self.rect:
            return self.rect
        return pygame.Rect(
            self.x - self.radio,
            self.y - self.radio,
            self.radio * 2,
            self.radio * 2
        )

    def dibujar(self, pantalla):
        """Dibuja moneda usando sprite o fallback"""
        if self.imagen and self.rect:
            self.rect.center = (self.x, self.y)
            pantalla.blit(self.imagen, self.rect)
        else:
            # Fallback: dibujar círculo
            pygame.draw.circle(pantalla, COLOR_MONEDA, (self.x, self.y), self.radio)
            pygame.draw.circle(pantalla, (255, 255, 150), (self.x, self.y), self.radio - 3, 2)


# ========== CLASE: ENEMIGO ==========
class Enemigo:
    """Enemigo que se mueve hacia el jugador"""
    
    def __init__(self, x, y, size=25, speed=2):
        self.rect = pygame.Rect(x, y, size, size)
        self.speed = speed
        self.vida = 1
        self.frame = 0
        self.contador_animacion = 0
        
        # Cargar sprite sheet del enemy
        self.frames = []
        try:
            sheet = pygame.image.load("assets/enemy_sheet.png")
            # Extraer frames (asume 4 columnas horizontales)
            sheet_width = sheet.get_width()
            sheet_height = sheet.get_height()
            frame_width = sheet_width // 4
            frame_height = sheet_height
            
            # Extraer 4 frames
            for i in range(4):
                frame = sheet.subsurface(
                    pygame.Rect(i * frame_width, 0, frame_width, frame_height)
                )
                frame = pygame.transform.scale(frame, (size, size))
                self.frames.append(frame)
        except:
            self.frames = []

    def actualizar(self, jugador_pos):
        """Mueve el enemigo hacia el jugador"""
        dx = jugador_pos[0] - self.rect.centerx
        dy = jugador_pos[1] - self.rect.centery
        distancia = math.sqrt(dx**2 + dy**2)
        
        if distancia > 0:
            self.rect.x += (dx / distancia) * self.speed
            self.rect.y += (dy / distancia) * self.speed

    def dibujar(self, pantalla):
        """Dibuja el enemigo con sprite o fallback"""
        if self.frames and len(self.frames) > 0:
            pantalla.blit(self.frames[self.frame], self.rect)
        else:
            # Fallback: dibujar rectángulo
            pygame.draw.rect(pantalla, COLOR_ENEMIGO, self.rect)
            pygame.draw.rect(pantalla, (255, 150, 150), self.rect, 2)

    def obtener_rect(self):
        return self.rect


# ========== CLASE: ESCUDO ==========
class Escudo:
    """Escudo que aparece en pantalla y se puede recoger"""
    
    def __init__(self, ancho, alto, radio=20):
        self.radio = radio
        self.ancho = ancho
        self.alto = alto
        self.respawnear()

    def respawnear(self):
        """Coloca el escudo en posición aleatoria"""
        self.x = random.randint(self.radio, self.ancho - self.radio)
        self.y = random.randint(self.radio, self.alto - self.radio)

    def obtener_rect(self):
        """Retorna rect para colisiones"""
        return pygame.Rect(
            self.x - self.radio,
            self.y - self.radio,
            self.radio * 2,
            self.radio * 2
        )

    def dibujar(self, pantalla):
        """Dibuja escudo con efecto visual"""
        # Círculo principal (verde)
        pygame.draw.circle(pantalla, COLOR_POWER_UP, (self.x, self.y), self.radio)
        # Borde
        pygame.draw.circle(pantalla, (150, 255, 200), (self.x, self.y), self.radio, 3)
        # Símbolo de escudo (línea horizontal dentro)
        pygame.draw.line(pantalla, (255, 255, 255), 
                        (self.x - self.radio // 2, self.y), 
                        (self.x + self.radio // 2, self.y), 2)


# ========== CLASE: POWER-UP ==========
class PowerUp:
    """Power-up que mejora temporalmente al jugador"""
    
    def __init__(self, x, y, tipo="escudo", radio=15):
        self.x = x
        self.y = y
        self.tipo = tipo  # "escudo" o "velocidad"
        self.radio = radio
        self.tiempo_vida = 300  # 5 segundos a 60 FPS

    def actualizar(self):
        """Reduce el tiempo de vida"""
        self.tiempo_vida -= 1
        return self.tiempo_vida > 0

    def obtener_rect(self):
        return pygame.Rect(
            self.x - self.radio,
            self.y - self.radio,
            self.radio * 2,
            self.radio * 2
        )

    def dibujar(self, pantalla):
        """Dibuja power-up con efecto parpadeante"""
        if self.tiempo_vida % 10 < 5:  # Efecto parpadeante
            pygame.draw.circle(pantalla, COLOR_POWER_UP, (self.x, self.y), self.radio)
            pygame.draw.circle(pantalla, (150, 255, 200), (self.x, self.y), self.radio - 3, 2)


# ========== CLASE: PUNTUACIÓN ==========
class Puntuacion:
    """Gestiona la puntuación del juego"""
    
    def __init__(self, fuente):
        self.puntos = 0
        self.fuente = fuente
        self.multiplicador = 1
        self.tiempo_multiplicador = 0

    def sumar(self, cantidad=1):
        """Suma puntos con multiplicador"""
        self.puntos += cantidad * self.multiplicador

    def activar_multiplicador(self, cantidad, duracion):
        """Activa multiplicador temporalmente"""
        self.multiplicador = cantidad
        self.tiempo_multiplicador = duracion

    def actualizar(self):
        """Actualiza el multiplicador"""
        if self.tiempo_multiplicador > 0:
            self.tiempo_multiplicador -= 1
        else:
            self.multiplicador = 1

    def reset(self):
        """Reinicia la puntuación"""
        self.puntos = 0
        self.multiplicador = 1
        self.tiempo_multiplicador = 0

    def dibujar(self, pantalla):
        """Dibuja la puntuación en pantalla"""
        texto = self.fuente.render(f"PUNTUACIÓN: {self.puntos}", True, (240, 240, 240))
        pantalla.blit(texto, (20, 20))
        
        if self.multiplicador > 1:
            mult_texto = self.fuente.render(f"x{self.multiplicador}", True, (255, 220, 60))
            pantalla.blit(mult_texto, (20, 60))


# ========== CLASE: JUEGO PRINCIPAL ==========
class Juego:
    """Controlador principal del juego"""
    
    def __init__(self):
        # Pantalla completa
        self.pantalla = pygame.display.set_mode((PANTALLA_ANCHO, PANTALLA_ALTO))
        pygame.display.set_caption(f"RECOGE LAS MONEDAS - {ALUMNO_NOMBRE}")
        
        self.reloj = pygame.time.Clock()
        self.fuente_grande = pygame.font.SysFont("arial", 48, bold=True)
        self.fuente_pequena = pygame.font.SysFont("arial", 32)
        self.fuente_mini = pygame.font.SysFont("arial", 24)
        
        # Gestor de sonidos
        self.sonidos = SoundManager()
        self.sonidos.load("moneda", "assets/coin.mp3")
        self.sonidos.load("enemigo", "hit_sound.wav")
        self.sonidos.load("powerup", "powerup_sound.wav")
        
        # Objetos del juego
        self.reiniciar_juego()
        
        # Estado
        self.ejecutando = True
        self.estado = "MENU"  # MENU, JUGANDO, GAME_OVER
        self.nivel = 1
        self.monedas_recolectadas = 0

    def reiniciar_juego(self):
        """Reinicia el estado del juego"""
        self.jugador = Jugador(PANTALLA_ANCHO // 2, PANTALLA_ALTO // 2)
        self.moneda = Moneda(PANTALLA_ANCHO, PANTALLA_ALTO)
        self.escudo_objeto = None  # Escudo a recoger (aparece cada 30 puntos)
        self.puntuacion = Puntuacion(self.fuente_pequena)
        
        self.enemigos = []
        self.power_ups = []
        self.contador_enemigos = 0
        
        self.vidas = 3
        self.tiene_escudo = False  # Si el jugador tiene escudo activado
        self.tiempo_invulnerable = 0
        
        self.monedas_recolectadas = 0
        self.ultimo_escudo_puntos = 0  # Puntuación cuando apareció el último escudo

    def manejar_eventos(self):
        """Maneja eventos del sistema"""
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.ejecutando = False
                return
            
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_ESCAPE:
                    self.ejecutando = False
                    return
                
                if self.estado == "MENU" and evento.key == pygame.K_SPACE:
                    self.estado = "JUGANDO"
                    self.reiniciar_juego()
                
                if self.estado == "GAME_OVER" and evento.key == pygame.K_SPACE:
                    self.estado = "MENU"

    def actualizar_logica(self):
        """Actualiza la lógica del juego"""
        if self.estado != "JUGANDO":
            return

        # Actualizar jugador
        self.jugador.manejar_entrada()
        self.jugador.actualizar(PANTALLA_ANCHO, PANTALLA_ALTO)

        # Actualizar puntuación
        self.puntuacion.actualizar()

        # Generar escudo cada 30 puntos
        if self.escudo_objeto is None and self.puntuacion.puntos >= self.ultimo_escudo_puntos + 30:
            self.escudo_objeto = Escudo(PANTALLA_ANCHO, PANTALLA_ALTO)
            self.ultimo_escudo_puntos = self.puntuacion.puntos

        # Controlar invulnerabilidad
        if self.tiempo_invulnerable > 0:
            self.tiempo_invulnerable -= 1

        # Crear enemigos progresivamente
        self.contador_enemigos += 1
        enemigos_max = 2 + (self.nivel - 1)
        velocidad_enemigos = 2 + (self.nivel - 1) * 0.5
        
        if self.contador_enemigos > (300 - self.nivel * 20) and len(self.enemigos) < enemigos_max:
            x = random.choice([random.randint(0, PANTALLA_ANCHO // 2), 
                              random.randint(PANTALLA_ANCHO // 2, PANTALLA_ANCHO)])
            y = random.choice([random.randint(0, PANTALLA_ALTO // 2), 
                              random.randint(PANTALLA_ALTO // 2, PANTALLA_ALTO)])
            self.enemigos.append(Enemigo(x, y, speed=velocidad_enemigos))
            self.contador_enemigos = 0

        # Actualizar enemigos
        pos_jugador = self.jugador.obtener_centro()
        for enemigo in self.enemigos[:]:
            enemigo.actualizar(pos_jugador)
            
            # Colisión con jugador
            if self.jugador.rect.colliderect(enemigo.obtener_rect()):
                if self.tiene_escudo:
                    self.enemigos.remove(enemigo)
                    self.tiene_escudo = False
                    self.sonidos.play("powerup")
                elif self.tiempo_invulnerable <= 0:  # Solo recibe daño si NO está invulnerable
                    self.sonidos.play("enemigo")
                    self.vidas -= 1
                    self.tiempo_invulnerable = 120  # 2 segundos de invulnerabilidad
                    
                    if self.vidas <= 0:
                        self.estado = "GAME_OVER"
                        return

        # Actualizar power-ups
        for powerup in self.power_ups[:]:
            if powerup.actualizar():
                if self.jugador.rect.colliderect(powerup.obtener_rect()):
                    self.sonidos.play("powerup")
                    if powerup.tipo == "escudo":
                        self.tiene_escudo = True
                    elif powerup.tipo == "velocidad":
                        self.puntuacion.activar_multiplicador(2, 300)
                    self.power_ups.remove(powerup)
            else:
                self.power_ups.remove(powerup)

        # Colisión con escudo objeto (a recoger)
        if self.escudo_objeto is not None and self.jugador.rect.colliderect(self.escudo_objeto.obtener_rect()):
            self.sonidos.play("powerup")
            self.tiene_escudo = True
            self.escudo_objeto = None  # Elimina el escudo (aparecerá en 30 puntos)

        # Colisión con moneda
        if self.jugador.rect.colliderect(self.moneda.obtener_rect()):
            self.sonidos.play("moneda")
            self.puntuacion.sumar(10)
            self.monedas_recolectadas += 1
            
            # Crear power-up ocasionalmente (solo multiplicadores, no escudos)
            if random.random() < 0.2:
                self.power_ups.append(PowerUp(self.moneda.x, self.moneda.y, tipo="velocidad"))
            
            self.moneda.respawnear()
            
            # Aumentar nivel cada 10 monedas
            if self.monedas_recolectadas % 10 == 0:
                self.nivel += 1

    def dibujar(self):
        """Dibuja todos los elementos en pantalla"""
        self.pantalla.fill(COLOR_FONDO)

        if self.estado == "MENU":
            self._dibujar_menu()
        elif self.estado == "JUGANDO":
            self._dibujar_juego()
        elif self.estado == "GAME_OVER":
            self._dibujar_game_over()

        pygame.display.flip()

    def _dibujar_menu(self):
        """Dibuja el menú principal"""
        titulo = self.fuente_grande.render("RECOGE LAS MONEDAS", True, (100, 255, 150))
        alumno = self.fuente_pequena.render(f"Alumno: {ALUMNO_NOMBRE}", True, (240, 240, 240))
        instrucciones = self.fuente_pequena.render("Presiona ESPACIO para comenzar", True, (200, 200, 200))
        controles = self.fuente_mini.render("WASD o Flechas para moverte | ESC para salir", True, (150, 150, 150))

        self.pantalla.blit(titulo, (PANTALLA_ANCHO // 2 - titulo.get_width() // 2, 
                                    PANTALLA_ALTO // 2 - 150))
        self.pantalla.blit(alumno, (PANTALLA_ANCHO // 2 - alumno.get_width() // 2, 
                                    PANTALLA_ALTO // 2 - 50))
        self.pantalla.blit(instrucciones, (PANTALLA_ANCHO // 2 - instrucciones.get_width() // 2, 
                                          PANTALLA_ALTO // 2 + 50))
        self.pantalla.blit(controles, (PANTALLA_ANCHO // 2 - controles.get_width() // 2, 
                                       PANTALLA_ALTO // 2 + 120))

    def _dibujar_juego(self):
        """Dibuja el juego en progreso"""
        # Dibujar elementos
        self.moneda.dibujar(self.pantalla)
        
        if self.escudo_objeto is not None:  # Solo dibuja si existe
            self.escudo_objeto.dibujar(self.pantalla)
        
        for powerup in self.power_ups:
            powerup.dibujar(self.pantalla)
        
        for enemigo in self.enemigos:
            enemigo.dibujar(self.pantalla)
        
        # Jugador con efecto de invulnerabilidad
        if self.tiempo_invulnerable > 0 and self.tiempo_invulnerable % 10 < 5:
            pass  # Parpadeo: no dibuja
        else:
            self.jugador.dibujar(self.pantalla)
        
        if self.tiene_escudo:
            pygame.draw.circle(self.pantalla, (100, 255, 150), 
                             self.jugador.obtener_centro(), self.jugador.rect.width // 2 + 10, 3)
        
        # UI
        self.puntuacion.dibujar(self.pantalla)
        
        vidas_texto = self.fuente_pequena.render(f"VIDAS: {self.vidas}", True, (255, 100, 100))
        self.pantalla.blit(vidas_texto, (PANTALLA_ANCHO - 250, 20))
        
        nivel_texto = self.fuente_pequena.render(f"NIVEL: {self.nivel}", True, (100, 200, 255))
        self.pantalla.blit(nivel_texto, (PANTALLA_ANCHO - 250, 60))

    def _dibujar_game_over(self):
        """Dibuja pantalla de Game Over"""
        game_over = self.fuente_grande.render("GAME OVER", True, (255, 100, 100))
        puntuacion_final = self.fuente_pequena.render(
            f"PUNTUACIÓN FINAL: {self.puntuacion.puntos}", True, (240, 240, 240)
        )
        monedas_text = self.fuente_pequena.render(
            f"Monedas Recolectadas: {self.monedas_recolectadas}", True, (255, 220, 60)
        )
        nivel_text = self.fuente_pequena.render(
            f"Nivel Alcanzado: {self.nivel}", True, (100, 200, 255)
        )
        reintentar = self.fuente_pequena.render("Presiona ESPACIO para volver al menú", True, (150, 150, 150))

        self.pantalla.blit(game_over, (PANTALLA_ANCHO // 2 - game_over.get_width() // 2, 
                                       PANTALLA_ALTO // 2 - 200))
        self.pantalla.blit(puntuacion_final, (PANTALLA_ANCHO // 2 - puntuacion_final.get_width() // 2, 
                                             PANTALLA_ALTO // 2 - 50))
        self.pantalla.blit(monedas_text, (PANTALLA_ANCHO // 2 - monedas_text.get_width() // 2, 
                                         PANTALLA_ALTO // 2 + 30))
        self.pantalla.blit(nivel_text, (PANTALLA_ANCHO // 2 - nivel_text.get_width() // 2, 
                                       PANTALLA_ALTO // 2 + 80))
        self.pantalla.blit(reintentar, (PANTALLA_ANCHO // 2 - reintentar.get_width() // 2, 
                                        PANTALLA_ALTO // 2 + 150))

    def ejecutar(self):
        """Bucle principal del juego"""
        while self.ejecutando:
            self.manejar_eventos()
            self.actualizar_logica()
            self.dibujar()
            self.reloj.tick(FPS)

        # Salida ordenada
        pygame.quit()
        sys.exit()


# ========== PUNTO DE ENTRADA ==========
if __name__ == "__main__":
    juego = Juego()
    juego.ejecutar()
