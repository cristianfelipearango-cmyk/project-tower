# Prototipo: un piso isométrico de salas aleatorias. Se ve una sala a la vez (como Isaac).
# Muévete con WASD o flechas. Cruza las puertas. Pisa la escalera para subir.
# 1-4 cambia de estilo (velocidad, fuerza, defensa, magia). Shift = dash. Espacio = saltar / levitar.
extends Node2D

const FloorRules = preload("res://scripts/floor_rules.gd")
const Dungeon = preload("res://scripts/dungeon.gd")
const Stats = preload("res://scripts/stats.gd")
const SPRITES := {
	"velocidad": preload("res://art/protagonista_velocidad.png"),
	"fuerza": preload("res://art/protagonista_fuerza.png"),
	"defensa": preload("res://art/protagonista_defensa.png"),
	"magia": preload("res://art/protagonista_magia.png"),
}
# Cada sprite es una hoja de cuadros de 32x48 (ver art/generar_protagonista.py):
# filas = vistas mirando a la derecha, columnas = cuadros de animación.
const FRAME_SIZE := Vector2(48, 48)
const ANIMS := {
	"quieto": {"frames": [0, 1, 2, 3, 4, 5], "fps": 4.0, "loop": true},
	"caminar": {"frames": [6, 7, 8, 9, 10, 11, 12, 13], "fps": 12.0, "loop": true},
	"salto": {"frames": [14, 15, 16], "fps": 6.0, "loop": false},
	"dash": {"frames": [17, 18, 19], "fps": 15.0, "loop": false},
	"levitar": {"frames": [20, 21, 22, 23], "fps": 6.0, "loop": true},
	"atacar": {"frames": [24, 25, 26, 27, 28, 29], "fps": 14.0, "loop": false},
}
# 8 direcciones en pantalla (0 = derecha, en sentido horario) -> [fila de la hoja, espejo]
const DIR_ROWS := [[2, false], [1, false], [0, false], [1, true], [2, true], [3, true], [4, false], [3, false]]

const TILE_W := 64.0
const TILE_H := 32.0
const ROOM_W := 11        # casillas de la sala en x
const ROOM_H := 9         # casillas de la sala en y
const WALL_H := 48.0      # alto de las paredes en píxeles, da la sensación 3D
const MARGIN := 0.3
const ZOOM := 2.0         # cámara más cerca; sigue al personaje

var rng := RandomNumberGenerator.new()
var floor_num := 1
var dungeon := {}
var room := Vector2i.ZERO
var player := Vector2(ROOM_W / 2.0, ROOM_H / 2.0)
var hud := Label.new()
var cam := Vector2(ROOM_W / 2.0, ROOM_H / 2.0)  # punto de la sala que mira la cámara

var build_name := "velocidad"
var build: Dictionary = {}
var hp := 0.0
var mana := 0.0
var dashes_left := 0
var dash_recharge := 0.0
var dash_left_time := 0.0
var dash_dir := Vector2.RIGHT
var last_dir := Vector2(1, 1).normalized()
var z := 0.0              # altura sobre el suelo en píxeles (salto / levitar)
var vz := 0.0
var anim_time := 0.0
var moving := false
var flying := false
var facing := Vector2.DOWN  # última dirección en pantalla
var anim_name := "quieto"
var attack_left := 0.0     # segundos que quedan de la animación de ataque
var momentum := 0.0        # impulso de velocidad, de 0 a 1
var bolt_rng := RandomNumberGenerator.new()
var fly_locked := false   # al agotar el maná hay que soltar Espacio para volver a levitar


func _ready() -> void:
	rng.randomize()
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST  # pixel art nítido
	var layer := CanvasLayer.new()
	add_child(layer)
	hud.position = Vector2(16, 16)
	hud.add_theme_font_size_override("font_size", 20)
	layer.add_child(hud)
	_set_build(build_name)
	_new_floor()


func _set_build(n: String) -> void:
	build_name = n
	build = Stats.BUILDS[n]
	hp = build.max_hp
	mana = build.max_mana
	dashes_left = build.dashes
	dash_recharge = 0.0


func _unhandled_input(event: InputEvent) -> void:
	if not (event is InputEventKey and event.pressed and not event.echo):
		return
	var idx: int = event.physical_keycode - KEY_1
	if idx >= 0 and idx < Stats.ORDER.size():
		_set_build(Stats.ORDER[idx])
	elif event.physical_keycode == KEY_SHIFT and dashes_left > 0 and dash_left_time <= 0.0:
		dashes_left -= 1
		dash_dir = last_dir
		dash_left_time = Stats.DASH_TIME
	elif event.physical_keycode == KEY_SPACE and build.can_jump and z == 0.0:
		vz = Stats.JUMP_VELOCITY
	elif event.physical_keycode == KEY_J:
		_attack()


func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		_attack()


func _attack() -> void:
	if attack_left <= 0.0:
		var a: Dictionary = ANIMS.atacar
		attack_left = a.frames.size() / a.fps


# Aún no hay enemigos; cuando los haya, llamar a esto al recibir un golpe.
func take_damage(amount: float) -> void:
	hp = maxf(0.0, hp - amount)
	momentum = 0.0

func _new_floor() -> void:
	dungeon = Dungeon.generate(rng, mini(6 + floor_num / 5, 20))
	_enter_room(dungeon.start, Vector2(ROOM_W / 2.0, ROOM_H / 2.0))


func _enter_room(cell: Vector2i, at: Vector2) -> void:
	room = cell
	player = at
	cam = at
	dungeon.rooms[room].visited = true
	_update_hud()


func _update_hud() -> void:
	var types := FloorRules.types_for(floor_num)
	var text := "Piso %d / %d" % [floor_num, FloorRules.TOTAL_FLOORS]
	if types.size() > 1:
		text += "   CHOQUE PENDIENTE: " + ", ".join(PackedStringArray(types))
	elif types.size() == 1:
		text += "   Especial: " + types[0]
	text += "\n\n[%s]  Vida %d   Daño %d   Vel %.1f   Dash %d/%d" % [
		build_name.to_upper(), hp, build.damage, build.speed, dashes_left, build.dashes]
	if build.can_fly:
		text += "   Maná %d/%d" % [mana, build.max_mana]
	if build_name == "velocidad":
		text += "   Impulso x%.1f" % (1.0 + Stats.MOMENTUM_BONUS * momentum)
	text += "\n1 Velocidad  2 Fuerza  3 Defensa  4 Magia"
	text += "\nWASD mover   Shift dash   J / clic atacar"
	if build.can_jump:
		text += "   Espacio saltar"
	if build.can_fly:
		text += "   Espacio (mantener) levitar"
	hud.text = text


func _process(delta: float) -> void:
	var input := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if input == Vector2.ZERO:
		input = Vector2(
			int(Input.is_physical_key_pressed(KEY_D)) - int(Input.is_physical_key_pressed(KEY_A)),
			int(Input.is_physical_key_pressed(KEY_S)) - int(Input.is_physical_key_pressed(KEY_W))).normalized()
	# El input es en pantalla; lo pasamos a la cuadrícula para que "arriba" se vea arriba.
	var grid_dir := Vector2(input.x / TILE_W + input.y / TILE_H, input.y / TILE_H - input.x / TILE_W)
	anim_time += delta
	moving = grid_dir != Vector2.ZERO
	if input != Vector2.ZERO:
		facing = input
	if moving:
		last_dir = grid_dir.normalized()
		player += last_dir * input.length() * build.speed * (1.0 + Stats.MOMENTUM_BONUS * momentum) * delta
	# El impulso solo sube con velocidad y mientras se mueve; al parar se pierde rápido.
	if moving and build_name == "velocidad":
		momentum = minf(1.0, momentum + delta / Stats.MOMENTUM_TIME)
	else:
		momentum = maxf(0.0, momentum - delta * 2.0)
	attack_left = maxf(0.0, attack_left - delta)
	_update_abilities(delta)
	var new_anim := _anim_name()
	if new_anim != anim_name:  # cada animación empieza desde su primer cuadro
		anim_name = new_anim
		anim_time = 0.0
	_handle_doors_and_walls()
	_check_stairs()
	cam = cam.lerp(player, minf(1.0, 8.0 * delta))
	scale = Vector2(ZOOM, ZOOM)
	position = get_viewport_rect().size / 2.0 - iso(cam) * ZOOM
	_update_hud()
	queue_redraw()


func _update_abilities(delta: float) -> void:
	# Dash
	if dash_left_time > 0.0:
		player += dash_dir * Stats.DASH_SPEED * delta
		dash_left_time -= delta
	if dashes_left < build.dashes:
		dash_recharge += delta
		if dash_recharge >= Stats.DASH_RECHARGE:
			dashes_left += 1
			dash_recharge = 0.0
	# Levitar (magia) gasta maná; al agotarse cae. El maná solo se recupera en el suelo.
	var holding := Input.is_physical_key_pressed(KEY_SPACE)
	if not holding:
		fly_locked = false
	flying = build.can_fly and holding and not fly_locked
	if flying:
		mana = maxf(0.0, mana - Stats.MANA_DRAIN * delta)
		fly_locked = mana == 0.0
		z = move_toward(z, Stats.FLY_HEIGHT, 120.0 * delta)
		vz = 0.0
		return
	if z == 0.0:
		mana = minf(build.max_mana, mana + Stats.MANA_REGEN * delta)
	# Salto (velocidad) y caída
	vz -= Stats.GRAVITY * delta
	z = maxf(0.0, z + vz * delta)
	if z == 0.0:
		vz = 0.0


func _handle_doors_and_walls() -> void:
	var in_door_x := absf(player.x - ROOM_W / 2.0) < 0.7
	var in_door_y := absf(player.y - ROOM_H / 2.0) < 0.7
	if player.y < 0 and in_door_x and _has_door(Vector2i.UP):
		_enter_room(room + Vector2i.UP, Vector2(player.x, ROOM_H - 0.6))
	elif player.y > ROOM_H and in_door_x and _has_door(Vector2i.DOWN):
		_enter_room(room + Vector2i.DOWN, Vector2(player.x, 0.6))
	elif player.x < 0 and in_door_y and _has_door(Vector2i.LEFT):
		_enter_room(room + Vector2i.LEFT, Vector2(ROOM_W - 0.6, player.y))
	elif player.x > ROOM_W and in_door_y and _has_door(Vector2i.RIGHT):
		_enter_room(room + Vector2i.RIGHT, Vector2(0.6, player.y))
	# Dentro del hueco de una puerta se puede pasar el borde; si no, choca con la pared.
	var min_y := -1.0 if in_door_x and _has_door(Vector2i.UP) else MARGIN
	var max_y := ROOM_H + 1.0 if in_door_x and _has_door(Vector2i.DOWN) else ROOM_H - MARGIN
	var min_x := -1.0 if in_door_y and _has_door(Vector2i.LEFT) else MARGIN
	var max_x := ROOM_W + 1.0 if in_door_y and _has_door(Vector2i.RIGHT) else ROOM_W - MARGIN
	player = Vector2(clampf(player.x, min_x, max_x), clampf(player.y, min_y, max_y))


func _check_stairs() -> void:
	if room == dungeon.exit and player.distance_to(Vector2(ROOM_W / 2.0, ROOM_H / 2.0)) < 0.8:
		floor_num = mini(floor_num + 1, FloorRules.TOTAL_FLOORS)
		_new_floor()


func _has_door(dir: Vector2i) -> bool:
	return dungeon.rooms.has(room + dir)


# Casilla de la cuadrícula -> píxel en pantalla (isométrico 2:1).
func iso(p: Vector2) -> Vector2:
	return Vector2((p.x - p.y) * TILE_W / 2.0, (p.x + p.y) * TILE_H / 2.0)


func _draw() -> void:
	var rtype: String = dungeon.rooms[room].type
	var special := not FloorRules.types_for(floor_num).is_empty()
	var base := Color(0.32, 0.3, 0.38)
	if rtype == "exit":
		base = Color(0.5, 0.22, 0.22) if special else Color(0.25, 0.38, 0.3)

	# Suelo
	for x in ROOM_W:
		for y in ROOM_H:
			var c := base.lightened(0.06) if (x + y) % 2 == 0 else base
			draw_colored_polygon(_quad(Vector2(x, y), Vector2(x + 1, y), Vector2(x + 1, y + 1), Vector2(x, y + 1)), c)

	# Paredes del fondo (altas) con huecos de puerta
	var wall := Color(0.45, 0.42, 0.55)
	for x in ROOM_W:
		if not (_has_door(Vector2i.UP) and x == ROOM_W / 2):
			_draw_wall(Vector2(x, 0), Vector2(x + 1, 0), WALL_H, wall)
	for y in ROOM_H:
		if not (_has_door(Vector2i.LEFT) and y == ROOM_H / 2):
			_draw_wall(Vector2(0, y + 1), Vector2(0, y), WALL_H, wall.darkened(0.2))

	# Objetos ordenados por profundidad (x + y), como un Y-sort
	var objects := [{"pos": player, "kind": "player"}]
	if rtype == "exit":
		objects.append({"pos": Vector2(ROOM_W / 2.0, ROOM_H / 2.0), "kind": "stairs"})
	objects.sort_custom(func(a, b): return a.pos.x + a.pos.y < b.pos.x + b.pos.y)
	for o in objects:
		if o.kind == "player":
			var shrink := 1.0 / (1.0 + z / 40.0)  # la sombra se achica al subir
			draw_colored_polygon(_ellipse(iso(o.pos), 12 * shrink, 6 * shrink), Color(0, 0, 0, 0.35))
			var feet := iso(o.pos) - Vector2(0, z)
			if dash_left_time > 0.0:  # estela del dash
				for i in [2, 1]:
					_draw_hero(feet - iso(dash_dir * 0.35 * i), Color(1, 1, 1, 0.25))
			_draw_hero(feet, Color.WHITE)
			if build_name == "velocidad":
				_draw_bolts(feet)
		else:
			for i in 3:
				_draw_prism(o.pos + Vector2(0.2, 0.2) * (1 - i), 0.6 - i * 0.15, 10 + i * 10, Color(0.75, 0.75, 0.8))

	# Paredes del frente (bajas, para no tapar al jugador)
	for x in ROOM_W:
		if not (_has_door(Vector2i.DOWN) and x == ROOM_W / 2):
			_draw_wall(Vector2(x, ROOM_H), Vector2(x + 1, ROOM_H), 10, wall.darkened(0.35))
	for y in ROOM_H:
		if not (_has_door(Vector2i.RIGHT) and y == ROOM_H / 2):
			_draw_wall(Vector2(ROOM_W, y), Vector2(ROOM_W, y + 1), 10, wall.darkened(0.45))

	_draw_minimap()


func _anim_name() -> String:
	if attack_left > 0.0:
		return "atacar"
	if dash_left_time > 0.0:
		return "dash"
	if flying or (build.can_fly and z > 0.0):
		return "levitar"
	if z > 0.0:
		return "salto"
	return "caminar" if moving else "quieto"


# Dibuja el cuadro actual con los pies en `feet`, mirando hacia `facing`.
func _draw_hero(feet: Vector2, tint: Color) -> void:
	var anim: Dictionary = ANIMS[anim_name]
	var frames: Array = anim.frames
	var fps: float = anim.fps * (1.0 + momentum if anim_name == "caminar" else 1.0)
	var i := int(anim_time * fps)
	var frame: int = frames[i % frames.size()] if anim.loop else frames[mini(i, frames.size() - 1)]
	var dir: int = posmod(roundi(facing.angle() / (PI / 4.0)), 8)
	var row: int = DIR_ROWS[dir][0]
	var src := Rect2(Vector2(frame, row) * FRAME_SIZE, FRAME_SIZE)
	draw_set_transform(feet, 0.0, Vector2(-1 if DIR_ROWS[dir][1] else 1, 1))
	draw_texture_rect_region(SPRITES[build_name], Rect2(Vector2(-FRAME_SIZE.x / 2, 2 - FRAME_SIZE.y), FRAME_SIZE), src, tint)
	draw_set_transform(Vector2.ZERO)


# Rayos pequeños alrededor del personaje: más y más brillantes con el impulso.
func _draw_bolts(feet: Vector2) -> void:
	bolt_rng.seed = int(Time.get_ticks_msec() / 70)  # cambian de forma unas 14 veces por segundo
	var count := 1 + int(momentum * 6.0)
	var alpha := 0.35 + 0.65 * momentum
	for b in count:
		var p := feet + Vector2(bolt_rng.randf_range(-11, 11), -bolt_rng.randf_range(3, 40))
		var pts := PackedVector2Array([p])
		for s in bolt_rng.randi_range(2, 4):
			p += Vector2(bolt_rng.randf_range(-2.5, 2.5), bolt_rng.randf_range(1.0, 2.5))
			pts.append(p)
		draw_polyline(pts, Color(0.35, 0.8, 1.0, alpha * 0.5), 2.0)
		draw_polyline(pts, Color(1.0, 0.97, 0.6, alpha), 1.0)


func _quad(a: Vector2, b: Vector2, c: Vector2, d: Vector2) -> PackedVector2Array:
	return PackedVector2Array([iso(a), iso(b), iso(c), iso(d)])


func _draw_wall(a: Vector2, b: Vector2, h: float, color: Color) -> void:
	var up := Vector2(0, -h)
	draw_colored_polygon(PackedVector2Array([iso(a), iso(b), iso(b) + up, iso(a) + up]), color)


# Caja vista en isométrico: dos caras laterales y la tapa.
func _draw_prism(center: Vector2, half: float, h: float, color: Color, lift := 0.0) -> void:
	var up := Vector2(0, -h)
	var off := Vector2(0, -lift)
	var l := iso(center + Vector2(-half, half)) + off
	var f := iso(center + Vector2(half, half)) + off
	var r := iso(center + Vector2(half, -half)) + off
	var back := iso(center + Vector2(-half, -half)) + off
	draw_colored_polygon(PackedVector2Array([l, f, f + up, l + up]), color.darkened(0.25))
	draw_colored_polygon(PackedVector2Array([f, r, r + up, f + up]), color.darkened(0.45))
	draw_colored_polygon(PackedVector2Array([back + up, r + up, f + up, l + up]), color)


func _ellipse(c: Vector2, rx: float, ry: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for i in 16:
		var a := TAU * i / 16.0
		pts.append(c + Vector2(cos(a) * rx, sin(a) * ry))
	return pts


func _draw_minimap() -> void:
	draw_set_transform(-position / ZOOM, 0.0, Vector2.ONE / ZOOM)  # coordenadas de pantalla
	var size := 14.0
	var origin := Vector2(get_viewport_rect().size.x - 120, 80)
	for cell in dungeon.rooms:
		var r: Dictionary = dungeon.rooms[cell]
		var seen: bool = r.visited
		for d in Dungeon.DIRS:  # salas vecinas de una visitada se ven en gris
			if dungeon.rooms.has(cell + d) and dungeon.rooms[cell + d].visited:
				seen = true
		if not seen:
			continue
		var col := Color(0.6, 0.6, 0.65) if r.visited else Color(0.3, 0.3, 0.35)
		if cell == dungeon.exit and r.visited:
			col = Color(0.9, 0.4, 0.4)
		if cell == room:
			col = Color(1, 0.85, 0.4)
		draw_rect(Rect2(origin + Vector2(cell) * (size + 3), Vector2(size, size)), col)
	draw_set_transform(Vector2.ZERO)
