# Estadísticas del personaje: cuatro estilos, cada uno con su habilidad especial.
extends RefCounted

const ORDER := ["velocidad", "fuerza", "defensa", "magia"]  # teclas 1, 2, 3, 4

const BUILDS := {
	# Más rápido, dos dashes y salto, pero pega menos.
	"velocidad": {"speed": 7.0, "damage": 6, "max_hp": 80, "dashes": 2, "can_jump": true, "can_fly": false, "max_mana": 0, "color": Color(0.35, 0.85, 1.0)},
	# Lo contrario: más lento, pega mucho más.
	"fuerza": {"speed": 4.5, "damage": 16, "max_hp": 110, "dashes": 1, "can_jump": false, "can_fly": false, "max_mana": 0, "color": Color(0.95, 0.45, 0.3)},
	# Como fuerza pero aguanta mucho más; casi sin movilidad (sin dash).
	"defensa": {"speed": 3.2, "damage": 12, "max_hp": 180, "dashes": 0, "can_jump": false, "can_fly": false, "max_mana": 0, "color": Color(0.6, 0.65, 0.7)},
	# Muy poderosa y puede levitar, pero el maná es limitado.
	"magia": {"speed": 5.0, "damage": 22, "max_hp": 70, "dashes": 1, "can_jump": false, "can_fly": true, "max_mana": 100.0, "color": Color(0.75, 0.45, 1.0)},
}

const DASH_SPEED := 18.0      # casillas por segundo durante el dash
const DASH_TIME := 0.15       # segundos
const DASH_RECHARGE := 1.0    # segundos por carga
const JUMP_VELOCITY := 260.0  # píxeles por segundo hacia arriba
const GRAVITY := 900.0
const FLY_HEIGHT := 40.0      # píxeles
const MANA_DRAIN := 30.0      # maná por segundo levitando
const MANA_REGEN := 10.0      # maná por segundo en el suelo
const MOMENTUM_TIME := 4.0    # segundos moviéndose sin recibir daño para llegar al impulso máximo (velocidad)
const MOMENTUM_BONUS := 0.8   # con impulso máximo se mueve un 80% más rápido
