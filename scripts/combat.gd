# Datos y reglas del combate (estilo de habilidad: combos, esquiva perfecta y parry).
extends RefCounted

# Golpes del combo de cada clase. time = duración del golpe (s), at = momento del impacto (s),
# mult = multiplicador del daño de la clase, reach/arc = alcance en casillas y ángulo en grados,
# push = retroceso al enemigo, stop = pausa al impacto (s).
const STYLES := {
	"velocidad": {
		"combo": [
			{"time": 0.16, "at": 0.06, "mult": 1.0, "reach": 1.2, "arc": 100.0, "push": 0.3, "stop": 0.03},
			{"time": 0.16, "at": 0.06, "mult": 1.0, "reach": 1.2, "arc": 100.0, "push": 0.3, "stop": 0.03},
			{"time": 0.16, "at": 0.06, "mult": 1.2, "reach": 1.2, "arc": 100.0, "push": 0.3, "stop": 0.04},
			{"time": 0.24, "at": 0.10, "mult": 2.0, "reach": 1.4, "arc": 140.0, "push": 1.2, "stop": 0.08},
		],
		"parry": 0.10, "perfect_dodge": 0.22, "taken": 1.0,
	},
	"fuerza": {
		"combo": [
			{"time": 0.42, "at": 0.24, "mult": 1.0, "reach": 1.7, "arc": 150.0, "push": 1.0, "stop": 0.08},
			{"time": 0.42, "at": 0.24, "mult": 1.2, "reach": 1.7, "arc": 150.0, "push": 1.0, "stop": 0.08},
			{"time": 0.60, "at": 0.36, "mult": 2.2, "reach": 2.0, "arc": 200.0, "push": 2.4, "stop": 0.16},
		],
		"parry": 0.12, "perfect_dodge": 0.15, "taken": 0.85,
	},
	"defensa": {
		"combo": [
			{"time": 0.30, "at": 0.12, "mult": 1.0, "reach": 1.3, "arc": 120.0, "push": 0.8, "stop": 0.06},
			{"time": 0.36, "at": 0.16, "mult": 1.5, "reach": 1.4, "arc": 140.0, "push": 1.6, "stop": 0.10},
		],
		"parry": 0.25, "perfect_dodge": 0.12, "taken": 0.5,
	},
	"magia": {
		# Cada golpe lanza un orbe que gasta maná; sin maná, golpea con el bastón.
		"combo": [
			{"time": 0.30, "at": 0.14, "mult": 1.0, "reach": 1.3, "arc": 120.0, "push": 0.5, "stop": 0.04},
			{"time": 0.30, "at": 0.14, "mult": 1.0, "reach": 1.3, "arc": 120.0, "push": 0.5, "stop": 0.04},
			{"time": 0.45, "at": 0.22, "mult": 1.6, "reach": 1.3, "arc": 120.0, "push": 1.2, "stop": 0.06},
		],
		"parry": 0.10, "perfect_dodge": 0.15, "taken": 1.0,
		"orb_cost": 12.0, "orb_speed": 9.0,
	},
}
const CHAIN_WINDOW := 0.35   # tras un golpe, tiempo para encadenar el siguiente
const PARRY_COOLDOWN := 0.5
const STAGGER_TIME := 1.3    # el enemigo queda aturdido tras un parry
const SLOWMO_TIME := 0.6     # segundos reales de cámara lenta tras una esquiva perfecta
const SLOWMO_SCALE := 0.3
const INVULN_TIME := 0.7
const COUNTER_MULT := 2.0    # el siguiente golpe tras un parry o esquiva perfecta hace el doble

const ENEMY := {"hp": 40.0, "speed": 2.2, "damage": 14.0, "reach": 1.3, "windup": 0.6, "lunge": 0.22, "lunge_speed": 7.0, "recover": 0.8, "size": 1.0}
const MINIBOSS := {"hp": 180.0, "speed": 2.4, "damage": 20.0, "reach": 1.7, "windup": 0.55, "lunge": 0.28, "lunge_speed": 8.0, "recover": 0.7, "size": 1.5}
const BOSS := {"hp": 320.0, "speed": 2.6, "damage": 26.0, "reach": 2.0, "windup": 0.5, "lunge": 0.3, "lunge_speed": 9.0, "recover": 0.6, "size": 1.9}


# Enemigos por sala según el piso (los pisos especiales tienen duelo en la sala de salida).
static func enemies_for(floor_num: int) -> int:
	return mini(1 + floor_num / 4, 5)


# Nota del piso, como en un torneo: premia esquivas perfectas y parries, castiga daño y lentitud.
static func rank_for(perfects: int, damage_ratio: float, seconds: float, rooms: int) -> String:
	var score := 100.0
	score -= clampf(damage_ratio, 0.0, 1.0) * 60.0
	score += minf(perfects * 8.0, 30.0)
	score -= maxf(0.0, seconds - rooms * 12.0) / 3.0
	if score >= 95.0:
		return "S"
	if score >= 80.0:
		return "A"
	if score >= 60.0:
		return "B"
	return "C"


# ¿El objetivo está dentro del alcance y del ángulo del golpe?
static func in_arc(from: Vector2, dir: Vector2, target: Vector2, reach: float, arc_deg: float) -> bool:
	var d := target - from
	if d.length() > reach:
		return false
	if d.length() < 0.2:
		return true
	return absf(rad_to_deg(dir.angle_to(d))) <= arc_deg / 2.0
