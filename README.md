# Tower

Juego para PC de subir una torre de 100 pisos. 2D con vista isométrica y exploración de salas tipo Isaac. Hecho con Godot 4.

## Cómo abrirlo

1. Instala Godot 4 (versión estándar) desde https://godotengine.org/download
2. Clona este repositorio.
3. En Godot: **Importar** → elige el archivo `project.godot` → **Ejecutar** (F5).

## Controles

- **WASD** o **flechas**: moverse.
- **1 2 3 4**: cambiar de estilo (velocidad, fuerza, defensa, magia).
- **Shift**: dash (velocidad tiene 2, fuerza y magia 1, defensa ninguno).
- **Espacio**: saltar (solo velocidad) o mantener para levitar (solo magia, gasta maná).
- Cruza los huecos de las paredes para pasar a otra sala.
- La sala más lejana del inicio tiene la escalera. Písala para subir de piso.

## Qué hay

- `scripts/dungeon.gd`: genera cada piso como una cuadrícula de salas conectadas (estilo Isaac). La salida es la sala más lejana del inicio.
- `scripts/floor_rules.gd`: reglas de pisos especiales como datos: ciudad cada 10, miniboss cada 9, boss cada 15.
- `art/`: sprites del protagonista, uno por clase y uno base sin clase. Cada hoja tiene 5 filas (abajo, abajo-lado, lado, arriba-lado, arriba; las otras 3 direcciones son espejo) y 19 cuadros de 32x48: 0-3 quieto, 4-9 caminar, 10-12 salto, 13-14 dash, 15-18 levitar. `generar_protagonista.py` las vuelve a crear.
- `scripts/stats.gd`: los cuatro estilos con sus números (velocidad, daño, vida, dashes, maná). Cambia ahí los valores para balancear.
- `scripts/main.gd`: dibuja la sala en isométrico, mueve al personaje y cambia de sala por las puertas. Minimapa arriba a la derecha.
- `tests/test_logic.gd`: autoprueba. Ejecuta `godot --headless --path . -s res://tests/test_logic.gd`.

## Pendiente de decidir

Decidido: en los pisos **30 y 60** (ciudad + boss) el boss invade la ciudad (`invasion`).

Pendiente: **45** (miniboss + boss) y **90** (ciudad + miniboss + boss). Cuando lo decidas, se anota en `RESOLVED` dentro de `scripts/floor_rules.gd`.

Todavía no hay enemigos, loot ni ciudades: este prototipo es solo el piso y el movimiento.
