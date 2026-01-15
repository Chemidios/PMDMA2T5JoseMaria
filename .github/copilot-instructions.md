# Instrucciones para Agentes IA - Videojuego Pygame

## 📌 Resumen del Proyecto

Videojuego educativo basado en **Pygame** que implementa un juego de recolección de monedas con mecánicas progresivas. El proyecto cubre conceptos de POO, gestión de eventos, colisiones, audio y UI en videojuegos.

**Archivo Principal:** `videojuego_final.py`

## 🏗️ Arquitectura General

### Patrón: Controlador Principal + Entidades

El juego sigue el patrón **Game Loop** estándar:
1. **Manejar Eventos** (`manejar_eventos()`)
2. **Actualizar Lógica** (`actualizar_logica()`)
3. **Renderizar** (`dibujar()`)
4. **Sincronizar FPS** (`reloj.tick(FPS)`)

### Componentes Clave

| Clase | Responsabilidad | Archivo |
|-------|-----------------|---------|
| `Juego` | Controlador principal, bucle del juego | videojuego_final.py |
| `Jugador` | Entidad controlable, colisiones límite | videojuego_final.py |
| `Moneda` | Objeto coleccionable, reposicionamiento aleatorio | videojuego_final.py |
| `Enemigo` | IA que persigue al jugador usando distancia Euclidiana | videojuego_final.py |
| `PowerUp` | Mejoras temporales (escudo/multiplicador) | videojuego_final.py |
| `Puntuacion` | Gestión de puntos y multiplicadores | videojuego_final.py |
| `SoundManager` | Sistema de audio robusto (tolerante a errores) | videojuego_final.py |

### Flujo de Datos

```
Eventos → manejar_eventos()
           ↓
         actualizar_logica() ← Jugador.manejar_entrada()
           ├─ Movimiento jugador
           ├─ Generación de enemigos
           ├─ Detección de colisiones (4 tipos)
           └─ Actualización de estado (vidas, puntos, nivel)
           ↓
         dibujar()
           ├─ Menú / Juego / Game Over
           └─ Renderización de entidades
```

## 🔑 Patrones y Convenciones Específicas

### 1. **Sistema de Estados del Juego**
```python
self.estado = "MENU" | "JUGANDO" | "GAME_OVER"
```
- Cada método de dibujado (`_dibujar_*`) maneja su estado
- Lógica separada para cada pantalla

### 2. **Detección de Colisiones**
- **Rect-based:** Eficiente para enemigos y jugador
- **Círculo-rect para monedas:** `Moneda.obtener_rect()` crea AABB para monedas circulares

```python
# Patrón estándar en el proyecto:
if self.jugador.rect.colliderect(entidad.obtener_rect()):
    # Acción...
```

### 3. **Gestión de Audio Robusta**
```python
self.sonidos = SoundManager()
self.sonidos.load("moneda", "coin_sound.wav")
self.sonidos.play("moneda")
```
- Tolerante a archivos faltantes (no bloquea el juego)
- Intenta síntesis de tonos si no hay archivos

### 4. **Escalado de Dificultad**
- **Más enemigos** conforme sube el nivel: `2 + (self.nivel - 1)`
- **Velocidad** aumenta: `2 + (self.nivel - 1) * 0.5`
- **Frecuencia** de aparición: `300 - self.nivel * 20`

### 5. **Efectos Visuales Simples**
- **Parpadeo:** `if tiempo % 10 < 5` para invulnerabilidad
- **Bordeados:** `pygame.draw.rect(..., width=3)` para resaltado

## 📐 Requisitos Técnicos Específicos

### Window Management
- **Fullscreen:** Se obtiene resolución con `pygame.display.Info().current_w/h`
- **Título:** Incluye nombre del alumno (configurable en `ALUMNO_NOMBRE`)
- **Salida Ordenada:** `pygame.quit()` + `sys.exit()` en `ejecutar()`

### FPS y Timing
- **Objetivo:** 60 FPS (configurable `FPS = 60`)
- **Sincronización:** `reloj.tick(FPS)` en cada iteración

### Sonidos
- Ubicar archivos `.wav` en el mismo directorio que el script:
  - `coin_sound.wav` - Recolectar moneda
  - `hit_sound.wav` - Colisión enemigo
  - `powerup_sound.wav` - Activar power-up

## 🎮 Flujos de Juego Clave

### Inicio
1. `__init__()` → Inicializa Pygame, pantalla fullscreen
2. Carga de recursos (`SoundManager`, fuentes)
3. Pantalla MENU esperando ESPACIO

### Gameplay Loop
1. Entrada: `Jugador.manejar_entrada()` (WASD / flechas)
2. Generación enemigos cada N frames (depende del nivel)
3. Actualización movimiento + colisiones
4. Renderizado separado por estado

### Game Over
- Triggerado cuando `vidas <= 0`
- Muestra estadísticas: puntuación, monedas, nivel
- ESPACIO regresa a MENU

## 🔧 Puntos de Extensión Comunes

### Agregar Nuevo Power-up
1. Definir en `PowerUp.__init__()` con nuevo `tipo`
2. Agregar lógica en `actualizar_logica()` (línea ~380)
3. Agregar sonido en `__init__()` de Juego

### Cambiar Dificultad
- Modifica fórmulas en líneas 353-355
- `enemigos_max`: número máximo simultáneo
- `velocidad_enemigos`: qué tan rápido persiguen

### Agregar Enemigo Especial
- Heredar de `Enemigo` y sobrescribir `actualizar()`
- Agregar a `self.enemigos` en el game loop

## ⚠️ Decisiones Arquitectónicas

### Por qué POO en lugar de procedural:
- **Reutilización:** Múltiples enemigos usan la misma clase
- **Claridad:** Responsabilidades separadas (Jugador, Moneda, Enemigo)
- **Enseñanza:** Introduce conceptos OOP en contexto educativo

### Por qué `SoundManager` con tolerancia a errores:
- Escuelas/labs pueden no tener archivos de audio
- Síntesis fallback permite jugar sin dependencias externas

### Por qué colliders rectangulares simples:
- Rendimiento: Más rápido que detección de círculos
- Suficiente precisión para mecánica educativa

## 🧪 Testing y Debugging

### Pruebas Manuales
```bash
# Probar con nombre alumno
python videojuego_final.py
# Verificar: Título, fullscreen, controles, sonidos, game over
```

### Debugging Común
- **No hay sonido:** Verifica si archivos .wav existen en la carpeta
- **Enemies no aparecen:** Revisa `contador_enemigos` reset en `reiniciar_juego()`
- **Controlador no responde:** Verifica `pygame.key.get_pressed()` en línea 190

## 📚 Referencias de Implementación

### Juego Original (recogePunto.py)
- Versión procedural simplificada
- Base para entender el concepto

### Progresión de Versiones
- `recogePunto2.py` - Introducción de POO (Player, Coin, Score, Game)
- `recogePunto3.py` - Agregar estados y SoundManager
- `videojuego_final.py` - Versión completa con enemigos, power-ups, progresión

## 📝 Convenciones de Código

- **Español:** Nombres de variables y métodos en español (educativo)
- **Snake_case:** `manejar_entrada()`, `obtener_rect()`
- **Constantes MAYUSCULAS:** `FPS = 60`, `PANTALLA_ANCHO`
- **Métodos privados con `_`:** `_dibujar_menu()`, `_dibujar_game_over()`
- **Docstrings:** Cada clase explica su responsabilidad

## 🎯 Criterios de Aceptación Implementados

✅ Tamaño ventana: **FULLSCREEN** con `pygame.display.Info()`  
✅ Título: **Incluye nombre del alumno** (configurable)  
✅ Salida: **Ordenada** con `pygame.quit()` y `sys.exit()`  
✅ Sonidos: **Sistema de audio robusto** con fallback  
✅ Puntuación: **Sistema completo** con multiplicadores y progresión  
✅ Originalidad: **Múltiples características** (enemigos, niveles, power-ups)  

---

**Última actualización:** Enero 2025 | Versión: 1.0
