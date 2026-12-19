# Genera la planta de un piso: cuadrícula de salas conectadas, estilo Isaac.
extends RefCounted

const DIRS := [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]


# Devuelve {"rooms": {Vector2i: {"type": String, "visited": bool}}, "start": Vector2i, "exit": Vector2i}
static func generate(rng: RandomNumberGenerator, room_count: int) -> Dictionary:
	var cells := {Vector2i.ZERO: true}
	var list: Array[Vector2i] = [Vector2i.ZERO]
	var attempts := 0
	while cells.size() < room_count:
		attempts += 1
		var c: Vector2i = list[rng.randi() % list.size()] + DIRS[rng.randi() % 4]
		if cells.has(c):
			continue
		# Como en Isaac: evitar salas pegadas a 2+ salas para que el mapa se ramifique.
		if _neighbor_count(cells, c) > 1 and attempts < 2000:
			continue
		cells[c] = true
		list.append(c)

	var dist := _distances(cells, Vector2i.ZERO)
	var exit := Vector2i.ZERO
	for c in dist:
		if dist[c] > dist[exit]:
			exit = c

	var rooms := {}
	for c in cells:
		rooms[c] = {"type": "normal", "visited": false}
	rooms[Vector2i.ZERO].type = "start"
	rooms[exit].type = "exit"
	return {"rooms": rooms, "start": Vector2i.ZERO, "exit": exit}


static func _neighbor_count(cells: Dictionary, c: Vector2i) -> int:
	var n := 0
	for d in DIRS:
		if cells.has(c + d):
			n += 1
	return n


static func _distances(cells: Dictionary, from: Vector2i) -> Dictionary:
	var dist := {from: 0}
	var queue: Array[Vector2i] = [from]
	while not queue.is_empty():
		var c: Vector2i = queue.pop_front()
		for d in DIRS:
			var n: Vector2i = c + d
			if cells.has(n) and not dist.has(n):
				dist[n] = dist[c] + 1
				queue.append(n)
	return dist
