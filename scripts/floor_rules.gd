# Reglas de pisos especiales de la torre, como datos simples.
extends RefCounted

const TOTAL_FLOORS := 100

const RULES := [
	{"type": "city", "every": 10},      # ciudad con loot
	{"type": "miniboss", "every": 9},
	{"type": "boss", "every": 15},      # boss principal
]

# Choques ya decididos: ciudad + boss = el boss invade la ciudad.
# PENDIENTE DE DECIDIR:
#   45: miniboss + boss
#   90: ciudad + miniboss + boss
const RESOLVED := {30: "invasion", 60: "invasion"}


# Tipos especiales de un piso. Vacío = piso normal (enemigos y loot aleatorios).
static func types_for(floor_num: int) -> Array:
	if RESOLVED.has(floor_num):
		return [RESOLVED[floor_num]]
	var types := []
	for rule in RULES:
		if floor_num % rule.every == 0:
			types.append(rule.type)
	return types


# Pisos con choque sin resolver.
static func conflicts() -> Array:
	var out := []
	for f in range(1, TOTAL_FLOORS + 1):
		if types_for(f).size() > 1:
			out.append(f)
	return out
