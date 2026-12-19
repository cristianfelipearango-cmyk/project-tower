# Prototipo: un piso isométrico de salas aleatorias. Se ve una sala a la vez (como Isaac).
# Muévete con WASD o flechas. Cruza las puertas. Pisa la escalera para subir.
# 1-4 cambia de estilo (velocidad, fuerza, defensa, magia). Shift = dash. Espacio = saltar / levitar.
# J / clic = atacar (combo). K / clic derecho = parry. Las salas se cierran hasta vencer a sus enemigos.
extends Node2D

const FloorRules = preload("res://scripts/floor_rules.gd")
const Dungeon = preload("res://scripts/dungeon.gd")
const Stats = preload("res://scripts/stats.gd")
const Combat = preload("res://scripts/combat.gd")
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
var facing := Vector2.DOWN  # hacia dónde mira en pantalla (sigue al mouse)
var aim_dir := Vector2(1, 1).normalized()  # hacia dónde apunta en la cuadrícula (hacia el mouse)
var anim_name := "quieto"
var attack_left := 0.0     # segundos que quedan de la animación de ataque
var momentum := 0.0        # impulso de velocidad, de 0 a 1
var bolt_rng := RandomNumberGenerator.new()
var fly_locked := false   # al agotar el maná hay que soltar Espacio para volver a levitar

# Combate
var style: Dictionary = {}
var combo_i := 0          # golpe actual del combo
var hit_left := 0.0       # tiempo que queda del golpe actual
var hit_done := false     # el golpe ya aplicó su daño
var chain_left := 0.0     # ventana para encadenar el siguiente golpe
var queued := false       # se pulsó atacar durante el golpe: encadena al terminar
var attack_total := 0.3
var parry_left := 0.0
var parry_cd := 0.0
var dash_age := 99.0      # segundos desde que empezó el dash
var invuln := 0.0
var counter := false      # el próximo golpe hace daño extra (tras parry o esquiva perfecta)
var hitstop := 0.0        # pausa al impacto, en segundos reales
var slowmo := 0.0         # cámara lenta, en segundos reales
var shake := 0.0
var enemies: Array = []
var orbs: Array = []
var popups: Array = []    # textos flotantes: {pos, text, color, life}
var floor_time := 0.0
var floor_damage := 0.0
var floor_perfects := 0
var banner := ""
var banner_left := 0.0
var dead_left := 0.0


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
	style = Combat.STYLES[n]
	combo_i = 0
	hit_left = 0.0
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
		dash_age = 0.0
		dash_dir = last_dir if moving else aim_dir
		dash_left_time = Stats.DASH_TIME
	elif event.physical_keycode == KEY_SPACE and build.can_jump and z == 0.0:
		vz = Stats.JUMP_VELOCITY
	elif event.physical_keycode == KEY_J:
		_attack()
	elif event.physical_keycode == KEY_K:
		_parry()


func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.pressed:
		if event.button_index == MOUSE_BUTTON_LEFT:
			_attack()
		elif event.button_index == MOUSE_BUTTON_RIGHT:
			_parry()


# ---------- combate del jugador ----------
func _attack() -> void:
	if dead_left > 0.0:
		return
	if hit_left > 0.0:
		queued = true
	else:
		_start_hit(combo_i if chain_left > 0.0 else 0)


func _start_hit(i: int) -> void:
	var combo: Array = style.combo
	combo_i = i % combo.size()
	var h: Dictionary = combo[combo_i]
	hit_left = h.time
	hit_done = false
	queued = false
	attack_left = h.time
	attack_total = h.time
	anim_name = "atacar"
	anim_time = 0.0


func _parry() -> void:
	if parry_cd <= 0.0 and dead_left <= 0.0:
		parry_left = style.parry
		parry_cd = style.parry + Combat.PARRY_COOLDOWN


func _update_combat(delta: float) -> void:
	parry_left = maxf(0.0, parry_left - delta)
	parry_cd = maxf(0.0, parry_cd - delta)
	invuln = maxf(0.0, invuln - delta)
	dash_age += delta
	if hit_left > 0.0:
		var h: Dictionary = style.combo[combo_i]
		if not hit_done and h.time - hit_left >= h.at:
			hit_done = true
			_apply_hit(h)
		hit_left -= delta
		if hit_left <= 0.0:
			chain_left = Combat.CHAIN_WINDOW
			combo_i = (combo_i + 1) % style.combo.size()
			if queued:
				_start_hit(combo_i)
	else:
		chain_left -= delta
		if chain_left <= 0.0:
			combo_i = 0


func _apply_hit(h: Dictionary) -> void:
	var dmg: float = build.damage * h.mult * (Combat.COUNTER_MULT if counter else 1.0)
	if build_name == "magia" and mana >= style.orb_cost:
		mana -= style.orb_cost
		orbs.append({"pos": player, "vel": aim_dir * style.orb_speed, "life": 1.2, "dmg": dmg, "counter": counter})
		counter = false
		return
	var hit_any := false
	for e in enemies:
		if e.hp > 0.0 and Combat.in_arc(player, aim_dir, e.pos, h.reach + 0.3 * (e.data.size - 1.0), h.arc):
			_damage_enemy(e, dmg, h.push, e.pos - player)
			hit_any = true
	if hit_any:
		hitstop = maxf(hitstop, h.stop)
		shake = maxf(shake, 2.0 + h.push * 2.0)
		counter = false


func _damage_enemy(e: Dictionary, dmg: float, push: float, dir: Vector2) -> void:
	if e.state == "stagger":
		dmg *= 1.5
	e.hp -= dmg
	e.flash = 0.12
	e.knock = dir.normalized() * push * 6.0 / e.data.size
	var col := Color(1, 0.85, 0.3) if counter or e.state == "stagger" else Color.WHITE
	_popup(e.pos, str(int(dmg)), col)
	# Los golpes pesados interrumpen a los enemigos normales.
	if push >= 1.0 and e.kind == "normal" and e.state == "windup":
		e.state = "recover"
		e.t = 0.4
	if e.hp <= 0.0:
		_popup(e.pos, "¡KO!", Color(1, 0.5, 0.4))
		shake = maxf(shake, 5.0)


func take_damage(amount: float) -> void:
	hp = maxf(0.0, hp - amount)
	momentum = 0.0
	floor_damage += amount
	invuln = Combat.INVULN_TIME
	shake = maxf(shake, 6.0)
	_popup(player, "-%d" % amount, Color(1, 0.3, 0.3))
	if hp <= 0.0:
		dead_left = 2.5
		banner = "Has caído. Vuelves al piso 1."
		banner_left = 2.5


func _popup(at: Vector2, text: String, color: Color) -> void:
	popups.append({"pos": at, "text": text, "color": color, "life": 0.8})


# ---------- enemigos ----------
func _spawn_enemies() -> void:
	enemies.clear()
	orbs.clear()
	var r: Dictionary = dungeon.rooms[room]
	if r.get("cleared", false) or r.type == "start":
		return
	var types := FloorRules.types_for(floor_num)
	if types == ["city"]:  # las ciudades son zonas seguras
		r["cleared"] = true
		return
	var strength := 1.0 + floor_num * 0.08
	if r.type == "exit" and (types.has("boss") or types.has("invasion")):
		_add_enemy(Combat.BOSS, "boss", strength)
	elif r.type == "exit" and types.has("miniboss"):
		_add_enemy(Combat.MINIBOSS, "miniboss", strength)
	else:
		for i in Combat.enemies_for(floor_num):
			_add_enemy(Combat.ENEMY, "normal", strength)


func _add_enemy(data: Dictionary, kind: String, strength: float) -> void:
	var pos := Vector2(ROOM_W / 2.0, ROOM_H / 2.0)
	for attempt in 20:  # lejos del jugador al entrar
		pos = Vector2(rng.randf_range(1.0, ROOM_W - 1.0), rng.randf_range(1.0, ROOM_H - 1.0))
		if pos.distance_to(player) > 3.5:
			break
	enemies.append({"pos": pos, "hp": data.hp * strength, "max_hp": data.hp * strength, "data": data, "kind": kind,
		"damage": data.damage * (1.0 + floor_num * 0.05), "state": "chase", "t": rng.randf_range(0.0, 0.6),
		"dir": Vector2.RIGHT, "flash": 0.0, "knock": Vector2.ZERO, "hit_player": false})


func _update_enemies(delta: float) -> void:
	for e in enemies:
		var d: Dictionary = e.data
		e.flash = maxf(0.0, e.flash - delta)
		if e.knock.length() > 0.01:
			e.pos += e.knock * delta
			e.knock = e.knock.move_toward(Vector2.ZERO, 30.0 * delta)
		var to_p: Vector2 = player - e.pos
		match e.state:
			"chase":
				e.t -= delta
				if to_p.length() <= d.reach + 0.2 and e.t <= 0.0:
					e.state = "windup"  # aviso: el enemigo brilla y se agacha antes de atacar
					e.t = d.windup
					e.dir = to_p.normalized()
				elif to_p.length() > d.reach * 0.8:
					e.pos += to_p.normalized() * d.speed * delta
			"windup":
				if e.t > 0.2:  # en el último instante deja de apuntar: se puede esquivar
					e.dir = to_p.normalized()
				e.t -= delta
				if e.t <= 0.0:
					e.state = "attack"
					e.t = d.lunge
					e.hit_player = false
			"attack":
				e.pos += e.dir * d.lunge_speed * delta
				if not e.hit_player and (player - e.pos).length() <= 0.5 + 0.3 * d.size and z < 20.0:
					e.hit_player = true
					_enemy_hits_player(e)
				e.t -= delta
				if e.t <= 0.0:
					e.state = "recover"
					e.t = d.recover
			"recover", "stagger":
				e.t -= delta
				if e.t <= 0.0:
					e.state = "chase"
					e.t = 0.3
		e.pos = Vector2(clampf(e.pos.x, 0.4, ROOM_W - 0.4), clampf(e.pos.y, 0.4, ROOM_H - 0.4))
	enemies = enemies.filter(func(e): return e.hp > 0.0)
	var r: Dictionary = dungeon.rooms[room]
	if enemies.is_empty() and not r.get("cleared", false):
		r["cleared"] = true
		if r.type != "start":
			_popup(player, "Sala despejada", Color(0.6, 1, 0.6))


func _enemy_hits_player(e: Dictionary) -> void:
	if parry_left > 0.0:  # parry: el enemigo queda aturdido y el siguiente golpe es crítico
		e.state = "stagger"
		e.t = Combat.STAGGER_TIME
		e.knock = -e.dir * 4.0
		hitstop = 0.14
		shake = maxf(shake, 4.0)
		counter = true
		floor_perfects += 1
		_popup(player, "¡PARRY!", Color(0.5, 0.9, 1))
		return
	if dash_left_time > 0.0:
		if dash_age <= style.perfect_dodge:  # esquiva perfecta: cámara lenta y contraataque
			slowmo = Combat.SLOWMO_TIME
			counter = true
			floor_perfects += 1
			_popup(player, "¡PERFECTA!", Color(1, 0.95, 0.5))
		return
	if invuln > 0.0:
		return
	player += e.dir * 0.6
	take_damage(e.damage * style.taken)


func _update_orbs(delta: float) -> void:
	for o in orbs:
		o.pos += o.vel * delta
		o.life -= delta
		for e in enemies:
			if o.life > 0.0 and e.hp > 0.0 and o.pos.distance_to(e.pos) <= 0.45 + 0.3 * e.data.size:
				var was := counter
				counter = o.counter
				_damage_enemy(e, o.dmg, 0.6, o.vel)
				counter = was
				hitstop = maxf(hitstop, 0.04)
				o.life = 0.0
		if o.pos.x < 0.0 or o.pos.y < 0.0 or o.pos.x > ROOM_W or o.pos.y > ROOM_H:
			o.life = 0.0
	orbs = orbs.filter(func(o): return o.life > 0.0)

func _new_floor() -> void:
	dungeon = Dungeon.generate(rng, mini(6 + floor_num / 5, 20))
	floor_time = 0.0
	floor_damage = 0.0
	floor_perfects = 0
	_enter_room(dungeon.start, Vector2(ROOM_W / 2.0, ROOM_H / 2.0))


func _enter_room(cell: Vector2i, at: Vector2) -> void:
	room = cell
	player = at
	cam = at
	dungeon.rooms[room].visited = true
	_spawn_enemies()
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
	text += "\nPerfectas %d   Enemigos %d   Combo %d/%d" % [floor_perfects, enemies.size(), combo_i + 1, style.combo.size()]
	if counter:
		text += "   ¡CONTRAATAQUE LISTO!"
	text += "\n1 Velocidad  2 Fuerza  3 Defensa  4 Magia"
	text += "\nWASD mover   Shift dash   J / clic atacar   K / clic der. parry"
	if build.can_jump:
		text += "   Espacio saltar"
	if build.can_fly:
		text += "   Espacio (mantener) levitar"
	hud.text = text


func _process(delta: float) -> void:
	var real := delta / Engine.time_scale  # tiempo real, sin cámara lenta
	if slowmo > 0.0:
		slowmo -= real
	Engine.time_scale = Combat.SLOWMO_SCALE if slowmo > 0.0 else 1.0
	shake = maxf(0.0, shake - 30.0 * real)
	banner_left = maxf(0.0, banner_left - real)
	for pp in popups:
		pp.life -= real
	popups = popups.filter(func(pp): return pp.life > 0.0)
	if dead_left > 0.0:
		dead_left -= real
		if dead_left <= 0.0:
			floor_num = 1
			_set_build(build_name)
			_new_floor()
		_update_camera(real)
		return
	if hitstop > 0.0:  # pausa al impacto: el mundo se congela un instante
		hitstop -= real
		_update_camera(real)
		return
	floor_time += delta
	var input := Input.get_vector("ui_left", "ui_right", "ui_up", "ui_down")
	if input == Vector2.ZERO:
		input = Vector2(
			int(Input.is_physical_key_pressed(KEY_D)) - int(Input.is_physical_key_pressed(KEY_A)),
			int(Input.is_physical_key_pressed(KEY_S)) - int(Input.is_physical_key_pressed(KEY_W))).normalized()
	# El input es en pantalla; lo pasamos a la cuadrícula para que "arriba" se vea arriba.
	var grid_dir := Vector2(input.x / TILE_W + input.y / TILE_H, input.y / TILE_H - input.x / TILE_W)
	anim_time += delta
	moving = grid_dir != Vector2.ZERO
	# El personaje mira y ataca hacia el mouse; WASD solo mueve.
	var mouse := get_local_mouse_position()
	var to_mouse := mouse - (iso(player) - Vector2(0, 20 + z))
	if to_mouse.length() > 2.0:
		facing = to_mouse
	var mouse_grid := Vector2(mouse.x / TILE_W + mouse.y / TILE_H, mouse.y / TILE_H - mouse.x / TILE_W)
	if mouse_grid.distance_to(player) > 0.05:
		aim_dir = (mouse_grid - player).normalized()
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
	_update_combat(delta)
	_update_enemies(delta)
	_update_orbs(delta)
	var new_anim := _anim_name()
	if new_anim != anim_name:  # cada animación empieza desde su primer cuadro
		anim_name = new_anim
		anim_time = 0.0
	_handle_doors_and_walls()
	_check_stairs()
	_update_camera(delta)


func _update_camera(delta: float) -> void:
	cam = cam.lerp(player, minf(1.0, 8.0 * delta))
	scale = Vector2(ZOOM, ZOOM)
	var jitter := Vector2(randf_range(-shake, shake), randf_range(-shake, shake))
	position = get_viewport_rect().size / 2.0 - iso(cam) * ZOOM + jitter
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
	if player.y < 0 and in_door_x and _door_open(Vector2i.UP):
		_enter_room(room + Vector2i.UP, Vector2(player.x, ROOM_H - 0.6))
	elif player.y > ROOM_H and in_door_x and _door_open(Vector2i.DOWN):
		_enter_room(room + Vector2i.DOWN, Vector2(player.x, 0.6))
	elif player.x < 0 and in_door_y and _door_open(Vector2i.LEFT):
		_enter_room(room + Vector2i.LEFT, Vector2(ROOM_W - 0.6, player.y))
	elif player.x > ROOM_W and in_door_y and _door_open(Vector2i.RIGHT):
		_enter_room(room + Vector2i.RIGHT, Vector2(0.6, player.y))
	# Dentro del hueco de una puerta se puede pasar el borde; si no, choca con la pared.
	var min_y := -1.0 if in_door_x and _door_open(Vector2i.UP) else MARGIN
	var max_y := ROOM_H + 1.0 if in_door_x and _door_open(Vector2i.DOWN) else ROOM_H - MARGIN
	var min_x := -1.0 if in_door_y and _door_open(Vector2i.LEFT) else MARGIN
	var max_x := ROOM_W + 1.0 if in_door_y and _door_open(Vector2i.RIGHT) else ROOM_W - MARGIN
	player = Vector2(clampf(player.x, min_x, max_x), clampf(player.y, min_y, max_y))


func _check_stairs() -> void:
	if room == dungeon.exit and enemies.is_empty() and player.distance_to(Vector2(ROOM_W / 2.0, ROOM_H / 2.0)) < 0.8:
		var nota := Combat.rank_for(floor_perfects, floor_damage / build.max_hp, floor_time, dungeon.rooms.size())
		banner = "Piso %d completado   Nota %s" % [floor_num, nota]
		banner_left = 3.0
		floor_num = mini(floor_num + 1, FloorRules.TOTAL_FLOORS)
		_new_floor()


func _has_door(dir: Vector2i) -> bool:
	return dungeon.rooms.has(room + dir)


# Como en Isaac: las puertas se cierran mientras queden enemigos.
func _door_open(dir: Vector2i) -> bool:
	return _has_door(dir) and enemies.is_empty()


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
	var locked := Color(0.55, 0.18, 0.2)
	for x in ROOM_W:
		if not (_has_door(Vector2i.UP) and x == ROOM_W / 2):
			_draw_wall(Vector2(x, 0), Vector2(x + 1, 0), WALL_H, wall)
		elif not _door_open(Vector2i.UP):
			_draw_wall(Vector2(x, 0), Vector2(x + 1, 0), WALL_H * 0.6, locked)
	for y in ROOM_H:
		if not (_has_door(Vector2i.LEFT) and y == ROOM_H / 2):
			_draw_wall(Vector2(0, y + 1), Vector2(0, y), WALL_H, wall.darkened(0.2))
		elif not _door_open(Vector2i.LEFT):
			_draw_wall(Vector2(0, y + 1), Vector2(0, y), WALL_H * 0.6, locked.darkened(0.2))

	# Objetos ordenados por profundidad (x + y), como un Y-sort
	var objects := [{"pos": player, "kind": "player"}]
	if rtype == "exit" and enemies.is_empty():
		objects.append({"pos": Vector2(ROOM_W / 2.0, ROOM_H / 2.0), "kind": "stairs"})
	for e in enemies:
		objects.append({"pos": e.pos, "kind": "enemy", "e": e})
	for o in orbs:
		objects.append({"pos": o.pos, "kind": "orb"})
	objects.sort_custom(func(a, b): return a.pos.x + a.pos.y < b.pos.x + b.pos.y)
	for o in objects:
		if o.kind == "player":
			var shrink := 1.0 / (1.0 + z / 40.0)  # la sombra se achica al subir
			draw_colored_polygon(_ellipse(iso(o.pos), 12 * shrink, 6 * shrink), Color(0, 0, 0, 0.35))
			var feet := iso(o.pos) - Vector2(0, z)
			if dash_left_time > 0.0:  # estela del dash
				for i in [2, 1]:
					_draw_hero(feet - iso(dash_dir * 0.35 * i), Color(1, 1, 1, 0.25))
			var blink := invuln > 0.0 and int(invuln * 20.0) % 2 == 0
			_draw_hero(feet, Color(1, 1, 1, 0.45) if blink else Color.WHITE)
			if build_name == "velocidad":
				_draw_bolts(feet)
			if parry_left > 0.0:  # escudo del parry
				draw_arc(feet - Vector2(0, 18), 16.0, 0.0, TAU, 24, Color(0.5, 0.9, 1.0, 0.9), 2.0)
			if counter:
				draw_arc(feet, 10.0, 0.0, TAU, 16, Color(1, 0.85, 0.3, 0.7), 1.0)
		elif o.kind == "enemy":
			_draw_enemy(o.e)
		elif o.kind == "orb":
			var c := iso(o.pos) - Vector2(0, 16)
			draw_circle(c, 6.0, Color(0.5, 0.9, 1.0, 0.35))
			draw_circle(c, 3.0, Color(0.85, 1.0, 1.0))
		else:
			for i in 3:
				_draw_prism(o.pos + Vector2(0.2, 0.2) * (1 - i), 0.6 - i * 0.15, 10 + i * 10, Color(0.75, 0.75, 0.8))

	# Paredes del frente (bajas, para no tapar al jugador)
	for x in ROOM_W:
		if not (_has_door(Vector2i.DOWN) and x == ROOM_W / 2) or not _door_open(Vector2i.DOWN):
			_draw_wall(Vector2(x, ROOM_H), Vector2(x + 1, ROOM_H), 10, wall.darkened(0.35) if not _has_door(Vector2i.DOWN) or x != ROOM_W / 2 else locked)
	for y in ROOM_H:
		if not (_has_door(Vector2i.RIGHT) and y == ROOM_H / 2) or not _door_open(Vector2i.RIGHT):
			_draw_wall(Vector2(ROOM_W, y), Vector2(ROOM_W, y + 1), 10, wall.darkened(0.45) if not _has_door(Vector2i.RIGHT) or y != ROOM_H / 2 else locked)

	for pp in popups:  # textos flotantes (daño, PARRY, PERFECTA)
		var rise: float = (0.8 - pp.life) * 30.0
		draw_string(ThemeDB.fallback_font, iso(pp.pos) - Vector2(20, 44 + rise), pp.text, HORIZONTAL_ALIGNMENT_CENTER, 40, 9, pp.color)

	_draw_minimap()
	_draw_screen_overlay()


func _draw_enemy(e: Dictionary) -> void:
	var d: Dictionary = e.data
	var p := iso(e.pos)
	var s: float = d.size
	draw_colored_polygon(_ellipse(p, 13 * s, 6.5 * s), Color(0, 0, 0, 0.35))
	var h := 26.0 * s
	var col := Color(0.38, 0.22, 0.5) if e.kind == "normal" else Color(0.6, 0.16, 0.18)
	match e.state:
		"windup":  # el aviso: zona de peligro en el suelo, parpadeo y se agacha
			var k: float = 1.0 - e.t / d.windup
			var zone := iso(e.pos + e.dir * d.reach * 0.6)
			draw_colored_polygon(_ellipse(zone, d.reach * 22.0, d.reach * 11.0), Color(1, 0.2, 0.15, 0.12 + 0.3 * k))
			col = Color(1, 0.35, 0.25) if int(k * 12.0) % 2 == 0 else col.lightened(0.3)
			h *= 1.0 - 0.25 * k
			draw_string(ThemeDB.fallback_font, p - Vector2(10, h + 14), "!", HORIZONTAL_ALIGNMENT_CENTER, 20, 14, Color(1, 0.9, 0.3))
		"attack":
			h *= 1.15
		"stagger":
			col = col.lerp(Color(1, 0.9, 0.3), 0.35)
			for i in 3:  # estrellas de aturdido
				var a := anim_time * 6.0 + i * TAU / 3.0
				draw_circle(p + Vector2(cos(a) * 10.0, -h - 6 + sin(a) * 3.0), 1.5, Color(1, 0.95, 0.4))
	if e.flash > 0.0:
		col = Color.WHITE
	_draw_prism(e.pos, 0.28 * s, h, col)
	for side in [-1, 1]:  # ojos
		draw_rect(Rect2(p + Vector2(side * 4 * s - 1, -h + 5 * s), Vector2(2, 2)), Color(1, 0.85, 0.3))
	var w := 20.0 * s
	draw_rect(Rect2(p - Vector2(w / 2, h + 8), Vector2(w, 2)), Color(0.1, 0.1, 0.1))
	draw_rect(Rect2(p - Vector2(w / 2, h + 8), Vector2(w * e.hp / e.max_hp, 2)), Color(0.9, 0.25, 0.25))


func _draw_screen_overlay() -> void:
	draw_set_transform(-position / ZOOM, 0.0, Vector2.ONE / ZOOM)  # coordenadas de pantalla
	var screen := get_viewport_rect().size
	for e in enemies:  # barra de vida del jefe arriba, como en un duelo
		if e.kind != "normal":
			var w := screen.x * 0.5
			var pos := Vector2(screen.x * 0.25, screen.y - 60)
			draw_rect(Rect2(pos, Vector2(w, 12)), Color(0.1, 0.1, 0.1, 0.8))
			draw_rect(Rect2(pos, Vector2(w * e.hp / e.max_hp, 12)), Color(0.85, 0.2, 0.2))
			draw_string(ThemeDB.fallback_font, pos - Vector2(0, 8), "MINIJEFE" if e.kind == "miniboss" else "JEFE", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color.WHITE)
	if banner_left > 0.0:
		draw_string(ThemeDB.fallback_font, Vector2(0, screen.y * 0.35), banner, HORIZONTAL_ALIGNMENT_CENTER, screen.x, 36, Color(1, 0.95, 0.8, minf(1.0, banner_left)))
	draw_set_transform(Vector2.ZERO)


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
	if anim_name == "atacar":  # cada golpe del combo dura distinto según la clase
		fps = frames.size() / attack_total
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
