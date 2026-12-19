# Autoprueba sin editor: godot --headless -s res://tests/test_logic.gd
extends SceneTree

const FloorRules = preload("res://scripts/floor_rules.gd")
const Dungeon = preload("res://scripts/dungeon.gd")
const Stats = preload("res://scripts/stats.gd")
const Combat = preload("res://scripts/combat.gd")


func _init() -> void:
	assert(FloorRules.types_for(1).is_empty())
	assert(FloorRules.types_for(9) == ["miniboss"])
	assert(FloorRules.types_for(10) == ["city"])
	assert(FloorRules.types_for(15) == ["boss"])
	assert(FloorRules.types_for(30) == ["invasion"])
	assert(FloorRules.conflicts() == [45, 90])

	var rng := RandomNumberGenerator.new()
	for s in 50:
		rng.seed = s
		var d := Dungeon.generate(rng, 12)
		assert(d.rooms.size() == 12)
		assert(d.exit != d.start)
		assert(Dungeon._distances(d.rooms, d.start).size() == 12)  # todo conectado
	var b := Stats.BUILDS
	assert(b.velocidad.speed > b.fuerza.speed and b.fuerza.speed > b.defensa.speed)
	assert(b.velocidad.damage < b.fuerza.damage)
	assert(b.defensa.max_hp > b.fuerza.max_hp and b.defensa.dashes < b.fuerza.dashes)
	assert(b.velocidad.dashes > b.fuerza.dashes)
	for n in Stats.ORDER:
		assert(b[n].can_jump == (n == "velocidad"))
		assert(b[n].can_fly == (n == "magia"))
	assert(Stats.MOMENTUM_BONUS > 0.0 and Stats.MOMENTUM_TIME > 0.0)
	# combate
	assert(Combat.rank_for(3, 0.0, 30.0, 6) == "S")
	assert(Combat.rank_for(0, 0.5, 60.0, 6) == "B")
	assert(Combat.rank_for(0, 0.8, 100.0, 6) == "C")
	assert(Combat.rank_for(0, 0.1, 60.0, 6) == "A")
	assert(Combat.in_arc(Vector2.ZERO, Vector2.RIGHT, Vector2(1, 0.2), 1.2, 100.0))
	assert(not Combat.in_arc(Vector2.ZERO, Vector2.RIGHT, Vector2(-1, 0), 1.2, 100.0))
	assert(not Combat.in_arc(Vector2.ZERO, Vector2.RIGHT, Vector2(3, 0), 1.2, 100.0))
	for n in Stats.ORDER:
		assert(Combat.STYLES.has(n))
	assert(Combat.STYLES.defensa.parry > Combat.STYLES.velocidad.parry)
	assert(Combat.STYLES.velocidad.perfect_dodge > Combat.STYLES.fuerza.perfect_dodge)
	print("OK: todas las pruebas pasaron")
	quit()
