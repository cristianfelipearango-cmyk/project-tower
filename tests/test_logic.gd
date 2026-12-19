# Autoprueba sin editor: godot --headless -s res://tests/test_logic.gd
extends SceneTree

const FloorRules = preload("res://scripts/floor_rules.gd")
const Dungeon = preload("res://scripts/dungeon.gd")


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
	print("OK: todas las pruebas pasaron")
	quit()
