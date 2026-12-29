extends CanvasLayer
class_name Hud
## Little on the screen: a dot, a short line of text, a talk box, a thin line for breath, red edges when hurt.
var dot: ColorRect; var hint: Label; var line: Label; var box: PanelContainer; var who: Label; var say: Label; var opts: VBoxContainer; var breath: ColorRect; var red: TextureRect; var black: ColorRect; var line_t := 0.0; var pick := Callable(); var menu: PanelContainer; var menu_box: VBoxContainer; var player: Player
func lab(size: int, col := Color(.93, .90, .82)) -> Label: var l := Label.new(); l.add_theme_font_size_override("font_size", size); l.add_theme_color_override("font_color", col); l.add_theme_color_override("font_outline_color", Color(0, 0, 0, .85)); l.add_theme_constant_override("outline_size", 6); return l
func style(a := .82) -> StyleBoxFlat: var s := StyleBoxFlat.new(); s.bg_color = Color(.045, .042, .038, a); s.set_content_margin_all(22); s.border_color = Color(.55, .48, .36, .55); s.border_width_top = 1; s.border_width_bottom = 1; return s
func _init() -> void:
	layer = 5; var f := SystemFont.new(); f.font_names = ["Georgia", "Gelasio", "DejaVu Serif", "serif"]; var th := Theme.new(); th.default_font = f; var root := Control.new(); root.theme = th; root.set_anchors_preset(Control.PRESET_FULL_RECT); root.mouse_filter = Control.MOUSE_FILTER_IGNORE; add_child(root)
	red = TextureRect.new(); var g := GradientTexture2D.new(); g.fill = GradientTexture2D.FILL_RADIAL; g.fill_from = Vector2(.5, .5); g.fill_to = Vector2(1.05, .5); g.gradient = Gradient.new(); g.gradient.offsets = [.45, 1]; g.gradient.colors = [Color(0, 0, 0, 0), Color(.30, .01, .01, .85)]; red.texture = g; red.set_anchors_preset(Control.PRESET_FULL_RECT); red.modulate.a = 0; red.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(red)
	black = ColorRect.new(); black.color = Color(0, 0, 0, 1); black.set_anchors_preset(Control.PRESET_FULL_RECT); black.modulate.a = 0; black.mouse_filter = Control.MOUSE_FILTER_IGNORE; root.add_child(black)
	dot = ColorRect.new(); dot.color = Color(1, 1, 1, .45); dot.set_anchors_and_offsets_preset(Control.PRESET_CENTER); dot.size = Vector2(3, 3); dot.position -= Vector2(1.5, 1.5); root.add_child(dot)
	hint = lab(20); hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER); hint.grow_horizontal = Control.GROW_DIRECTION_BOTH; hint.position.y += 46; root.add_child(hint)
	line = lab(25); line.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); line.grow_horizontal = Control.GROW_DIRECTION_BOTH; line.grow_vertical = Control.GROW_DIRECTION_BEGIN; line.offset_bottom = -96; line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER; line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; line.custom_minimum_size = Vector2(1080, 0); root.add_child(line)
	breath = ColorRect.new(); breath.color = Color(.86, .82, .70, .7); breath.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); breath.size = Vector2(220, 2); breath.offset_top = -44; breath.offset_bottom = -42; breath.offset_left = -110; breath.offset_right = 110; breath.pivot_offset = Vector2(110, 1); root.add_child(breath)
	box = PanelContainer.new(); box.add_theme_stylebox_override("panel", style()); box.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM); box.custom_minimum_size = Vector2(860, 0); box.grow_horizontal = Control.GROW_DIRECTION_BOTH; box.grow_vertical = Control.GROW_DIRECTION_BEGIN; box.offset_bottom = -28; box.visible = false; root.add_child(box)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation", 12); box.add_child(v); who = lab(18, Color(.80, .64, .38)); v.add_child(who); say = lab(23); say.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART; v.add_child(say); opts = VBoxContainer.new(); v.add_child(opts)
	menu = PanelContainer.new(); menu.add_theme_stylebox_override("panel", style(.94)); menu.set_anchors_and_offsets_preset(Control.PRESET_CENTER); menu.grow_horizontal = Control.GROW_DIRECTION_BOTH; menu.grow_vertical = Control.GROW_DIRECTION_BOTH; menu.visible = false; root.add_child(menu); menu_box = VBoxContainer.new(); menu_box.add_theme_constant_override("separation", 10); menu.add_child(menu_box)
	# the held mouse stands on the middle of the screen: nothing there may catch it, or the player can not look or fight (the white dot did)
	for c: Control in root.find_children("*", "Control", true, false): if not (c == menu or c == box or menu.is_ancestor_of(c) or box.is_ancestor_of(c)): c.mouse_filter = Control.MOUSE_FILTER_IGNORE

func tell(t: String, secs := 4.0) -> void: line.text = t; line_t = secs
func talk(name_: String, text: String, options: Array, cb: Callable) -> void:
	who.text = name_; say.text = text; pick = cb; box.visible = true
	for c in opts.get_children(): c.queue_free()
	for i in options.size(): var l := lab(20, Color(.80, .78, .70)); l.text = "%d.  %s" % [i + 1, options[i][0]]; opts.add_child(l)
	set_meta("n", options.size())
func close() -> void: box.visible = false; pick = Callable()
func _unhandled_input(e: InputEvent) -> void:
	if box.visible and e is InputEventKey and e.pressed and not e.echo: var n: int = e.keycode - KEY_1; if n >= 0 and n < int(get_meta("n", 0)): get_viewport().set_input_as_handled(); pick.call(n)
func _process(dt: float) -> void:
	line_t -= dt; line.modulate.a = clampf(line_t * 1.5, 0, 1)
	if player: breath.scale.x = player.stamina / 100; breath.modulate.a = move_toward(breath.modulate.a, 0.0 if player.stamina > 98 else 1.0, dt * 3); red.modulate.a = clampf((1 - player.since_hurt) * .8, 0, .8) + clampf((38 - player.hp) / 60, 0, .55) * (.85 + .15 * sin(Time.get_ticks_msec() * .006)); dot.visible = not box.visible and not menu.visible
