# Tower

Juego para PC de subir una torre de 100 pisos. 2D con vista isométrica y exploración de salas tipo Isaac. Hecho con Godot 4.

## Cómo abrirlo

1. Instala Godot 4 (versión estándar) desde https://godotengine.org/download
2. Clona este repositorio.
3. En Godot: **Importar** → elige el archivo `project.godot` → **Ejecutar** (F5).

## Controles

- **WASD** o **flechas**: moverse.
- Cruza los huecos de las paredes para pasar a otra sala.
- La sala más lejana del inicio tiene la escalera. Písala para subir de piso.

## Qué hay

- `scripts/dungeon.gd`: genera cada piso como una cuadrícula de salas conectadas (estilo Isaac). La salida es la sala más lejana del inicio.
- `scripts/floor_rules.gd`: reglas de pisos especiales como datos: ciudad cada 10, miniboss cada 9, boss cada 15.
- `scripts/main.gd`: dibuja la sala en isométrico, mueve al personaje y cambia de sala por las puertas. Minimapa arriba a la derecha.
- `tests/test_logic.gd`: autoprueba. Ejecuta `godot --headless --path . -s res://tests/test_logic.gd`.

## Pendiente de decidir

Decidido: en los pisos **30 y 60** (ciudad + boss) el boss invade la ciudad (`invasion`).

Pendiente: **45** (miniboss + boss) y **90** (ciudad + miniboss + boss). Cuando lo decidas, se anota en `RESOLVED` dentro de `scripts/floor_rules.gd`.

Todavía no hay enemigos, loot ni ciudades: este prototipo es solo el piso y el movimiento.
