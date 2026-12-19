# Tower

Juego para PC de subir una torre de 100 pisos. 2D con vista isométrica y exploración de salas tipo Isaac. Hecho con Godot 4.

## Cómo abrirlo

1. Instala Godot 4 (versión estándar) desde https://godotengine.org/download
2. Clona este repositorio.
3. En Godot: **Importar** → elige el archivo `project.godot` → **Ejecutar** (F5).

## Controles

- **WASD** o **flechas**: moverse.
- **Mouse**: el personaje mira y ataca hacia donde apuntas.
- **1 2 3 4**: cambiar de estilo (velocidad, fuerza, defensa, magia).
- **Shift**: dash (velocidad tiene 2, fuerza y magia 1, defensa ninguno).
- **J** o **clic izquierdo**: atacar. Pulsa a ritmo para encadenar el combo (Velocidad 4 golpes, Fuerza 3 pesados, Defensa 2, Magia lanza orbes con maná).
- **K** o **clic derecho**: parry. Si el enemigo te golpea justo en ese instante, queda aturdido y tu siguiente golpe hace el doble.
- **Shift** justo antes de un golpe: esquiva perfecta, con cámara lenta y contraataque.
- **Espacio**: saltar (solo velocidad) o mantener para levitar (solo magia, gasta maná).
- Cruza los huecos de las paredes para pasar a otra sala.
- La sala más lejana del inicio tiene la escalera. Písala para subir de piso.

## Qué hay

- `scripts/dungeon.gd`: genera cada piso como una cuadrícula de salas conectadas (estilo Isaac). La salida es la sala más lejana del inicio.
- `scripts/floor_rules.gd`: reglas de pisos especiales como datos: ciudad cada 10, miniboss cada 9, boss cada 15.
- `art/`: hojas de sprites del protagonista, una por clase y una base sin clase. 5 filas (abajo, abajo-lado, lado, arriba-lado, arriba; las otras 3 direcciones son espejo) y 30 cuadros de 48x48: 0-5 quieto, 6-13 caminar, 14-16 salto, 17-19 dash, 20-23 levitar, 24-29 atacar. `generar_protagonista.py` las vuelve a crear.
- `scripts/stats.gd`: los cuatro estilos con sus números (velocidad, daño, vida, dashes, maná). Cambia ahí los valores para balancear.
- `scripts/main.gd`: dibuja la sala en isométrico, mueve al personaje y cambia de sala por las puertas. Minimapa arriba a la derecha.
- `tests/test_logic.gd`: autoprueba. Ejecuta `godot --headless --path . -s res://tests/test_logic.gd`.

## Combate

- Los enemigos avisan antes de atacar: parpadean, se agachan, sale un **!** y una zona roja en el suelo. Al final del aviso dejan de apuntar, así que se puede esquivar.
- Las salas se cierran hasta vencer a todos (como en Isaac). Las ciudades no tienen enemigos.
- Minijefe cada 9 pisos y jefe cada 15 en la sala de la escalera, con barra de vida grande.
- Al subir de piso sale una nota (S, A, B, C) según esquivas perfectas y parries, el daño recibido y el tiempo. Ver `scripts/combat.gd`.

## Pendiente de decidir

Decidido: en los pisos **30 y 60** (ciudad + boss) el boss invade la ciudad (`invasion`).

Pendiente: **45** (miniboss + boss) y **90** (ciudad + miniboss + boss). Cuando lo decidas, se anota en `RESOLVED` dentro de `scripts/floor_rules.gd`.

Todavía no hay enemigos, loot ni ciudades: este prototipo es solo el piso y el movimiento.
