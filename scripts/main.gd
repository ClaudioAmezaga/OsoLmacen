extends Node2D

# --- VARIABLES DE ESTADO ---
var semana = 1
var anio = 1
var caja = 100.0

# --- ALMACÉN ---
var cap_almacen_total = 200
var stock_almacen = {"miel": 50, "papel": 50} 
var stock_tienda = {"miel": 20, "papel": 20} 
var cap_tienda = {"miel": 100, "papel": 100}

# --- CONFIGURACIÓN Y COSTES ---
const COST_COMPRA = {"miel": 2.0, "papel": 0.5}
const COST_TRANSPORTE = {"miel": 0.2, "papel": 0.1}
const COST_IMPRESION_PAPEL = 0.2
const ALPHA_PRECIO = {"miel": 0.02, "papel": 0.01}

# --- TIENDAS ---
var nivel_calidad = {"miel": 1, "papel": 1}
var precio_actual = {"miel": 10.0, "papel": 2.0}
var almacen_orders_locked = false
var multiplicador_publi_miel = 1.0 

# --- REFERENCIAS UI ---
onready var lbl_estado_global = $UI/EstadoGlobal
onready var vent_miel = $UI/VentanaMiel
onready var vent_periodicos = $UI/VentanaPeriodicos
onready var vent_almacen = $UI/VentanaAlmacen
onready var vent_desarrollo = $UI/VentanaDesarrollo
onready var txt_desarrollo = $UI/VentanaDesarrollo/TextoDebug

var almacen_row_widgets = {} 

func _ready():
	# Forzamos el modo de estiramiento programáticamente
	# Volvemos a la resolución base de 1024x600 para que tus cajas recuperen su tamaño.
	# STRETCH_ASPECT_EXPAND permitirá ver más espacio a la derecha si maximizas, sin mover lo de la izquierda.
	get_tree().set_screen_stretch(SceneTree.STRETCH_MODE_2D, SceneTree.STRETCH_ASPECT_EXPAND, Vector2(1024, 600))
	
	# Eliminamos la maximización para que solo se vea el marco definido
	randomize()
	_construir_tabla_almacen()
	_ocultar_todas_ventanas()
	_actualizar_vista()

func _ocultar_todas_ventanas():
	vent_miel.hide()
	vent_periodicos.hide()
	vent_almacen.hide()

func _on_AvanzarSemana_pressed():
	var pedido_miel = _get_pedido_val("miel")
	var pedido_papel = _get_pedido_val("papel")
	var envio_miel = int(vent_miel.get_node("InputEnvio").value)
	var envio_papel = int(vent_periodicos.get_node("InputEnvio").value)
	
	var libre = cap_almacen_total - (stock_almacen["miel"] + stock_almacen["papel"])
	if (pedido_miel + pedido_papel) > libre:
		print("No hay espacio suficiente en el almacén")
		return

	var coste_total = (pedido_miel * COST_COMPRA["miel"]) + (pedido_papel * COST_COMPRA["papel"])
	coste_total += (envio_miel * COST_TRANSPORTE["miel"]) + (envio_papel * COST_TRANSPORTE["papel"])
	
	caja -= coste_total
	stock_almacen["miel"] += pedido_miel
	stock_almacen["papel"] += pedido_papel
	
	var real_miel = min(envio_miel, min(stock_almacen["miel"], cap_tienda["miel"] - stock_tienda["miel"]))
	stock_almacen["miel"] -= real_miel
	stock_tienda["miel"] += real_miel
	
	var real_papel = min(envio_papel, min(stock_almacen["papel"], cap_tienda["papel"] - stock_tienda["papel"]))
	stock_almacen["papel"] -= real_papel
	stock_tienda["papel"] += real_papel

	var demanda_miel = _calcular_demanda_producto("miel")
	var demanda_papel = _calcular_demanda_producto("papel")

	var ventas_miel = min(demanda_miel, stock_tienda["miel"])
	var ventas_papel = min(demanda_papel, stock_tienda["papel"])
	
	stock_tienda["miel"] -= ventas_miel
	stock_tienda["papel"] -= ventas_papel
	
	caja += (ventas_miel * precio_actual["miel"]) + (ventas_papel * precio_actual["papel"])
	caja -= (ventas_papel * COST_IMPRESION_PAPEL)

	stock_tienda["papel"] = 0

	semana += 1
	if semana > 60:
		semana = 1
		anio += 1
	
	_actualizar_vista()

func _calcular_demanda_producto(prod: String) -> int:
	var media = 40.0 + (nivel_calidad[prod] * 20.0)
	var sigma = 10.0 + (nivel_calidad[prod] * 5.0)
	var base = gauss(media, sigma)
	if prod == "miel": base *= multiplicador_publi_miel
	var final = base * exp(-ALPHA_PRECIO[prod] * precio_actual[prod])
	return int(max(0, round(final)))

func gauss(mean, std_dev):
	var x = randf()
	var y = randf()
	if x == 0: x = 0.0001
	return mean + std_dev * (sqrt(-2.0 * log(x)) * cos(2.0 * PI * y))

func _actualizar_vista():
	lbl_estado_global.text = "Semana %d | Año %d | Caja %.2f €" % [semana, anio, caja]
	$UI/CajaMiel/Contenido.text = "TIENDA MIEL\nStock: %d / %d" % [stock_tienda["miel"], cap_tienda["miel"]]
	$UI/CajaPeriodicos/Contenido.text = "TIENDA PERIÓDICOS\nStock: %d" % [stock_tienda["papel"]]
	var ocupado = stock_almacen["miel"] + stock_almacen["papel"]
	$UI/CajaAlmacen/Contenido.text = "ALMACÉN\nOcupado: %d / %d" % [ocupado, cap_almacen_total]
	$UI/VentanaAlmacen/Root/CajaLabel.text = "Caja disponible: %.2f €" % caja
	$UI/VentanaAlmacen/Root/Bottom/CapacidadLabel.text = "Total: %d | Ocupado: %d | Libre: %d" % [cap_almacen_total, ocupado, cap_almacen_total - ocupado]
	if almacen_row_widgets.has("miel"): almacen_row_widgets["miel"].actual.text = str(stock_almacen["miel"])
	if almacen_row_widgets.has("papel"): almacen_row_widgets["papel"].actual.text = str(stock_almacen["papel"])
	_dibujar_grid_almacen()

func _construir_tabla_almacen():
	var rows_node = $UI/VentanaAlmacen/Root/Columns/Left/LeftPad/LeftVBox/Rows
	for c in rows_node.get_children(): c.queue_free()
	almacen_row_widgets.clear()
	for p in ["miel", "papel"]:
		var row = HBoxContainer.new()
		var lbl_nom = Label.new(); lbl_nom.text = "Miel" if p == "miel" else "Periódicos"; lbl_nom.rect_min_size = Vector2(120, 0)
		var lbl_act = Label.new(); lbl_act.rect_min_size = Vector2(90, 0); lbl_act.align = Label.ALIGN_CENTER
		var sb = SpinBox.new(); sb.max_value = 1000
		row.add_child(lbl_nom); row.add_child(lbl_act); row.add_child(sb)
		rows_node.add_child(row)
		almacen_row_widgets[p] = {"actual": lbl_act, "pedido": sb}

func _get_pedido_val(p) -> int: return int(almacen_row_widgets[p].pedido.value) if almacen_row_widgets.has(p) else 0

func _dibujar_grid_almacen():
	var grid = $UI/VentanaAlmacen/Root/Columns/Right/RightPad/StorageScroll/StorageGrid
	for c in grid.get_children(): c.queue_free()
	for i in range(cap_almacen_total):
		var rect = ColorRect.new(); rect.rect_min_size = Vector2(12, 12)
		if i < stock_almacen["miel"]: rect.color = Color("f5b041")
		elif i < stock_almacen["miel"] + stock_almacen["papel"]: rect.color = Color("5dade2")
		else: rect.color = Color("d5dbdb")
		grid.add_child(rect)

func _on_AbrirAlmacen_pressed():
	_ocultar_todas_ventanas()
	vent_almacen.show()

func _on_AbrirMiel_pressed():
	_ocultar_todas_ventanas()
	vent_miel.show()
	vent_miel.get_node("InfoMiel").text = "Nivel: %d | Precio: %.2f €" % [nivel_calidad["miel"], precio_actual["miel"]]

func _on_AbrirPeriodicos_pressed():
	_ocultar_todas_ventanas()
	vent_periodicos.show()
	vent_periodicos.get_node("InfoPeriodicos").text = "Nivel: %d | Precio: %.2f €" % [nivel_calidad["papel"], precio_actual["papel"]]

func _on_GuardarMiel_pressed():
	precio_actual["miel"] = vent_miel.get_node("InputPrecio").value
	_actualizar_vista()
func _on_GuardarPeriodicos_pressed():
	precio_actual["papel"] = vent_periodicos.get_node("InputPrecio").value
	_actualizar_vista()

func _on_MejorarMiel_pressed():
	var c = 50.0 * nivel_calidad["miel"]; if caja >= c: caja -= c; nivel_calidad["miel"] += 1; _actualizar_vista()
func _on_MejorarPeriodicos_pressed():
	var c = 40.0 * nivel_calidad["papel"]; if caja >= c: caja -= c; nivel_calidad["papel"] += 1; _actualizar_vista()

func _on_ExpandirAlmacen_pressed():
	var extra = int($UI/VentanaAlmacen/Root/Bottom/ExpandirInput.value); var c = extra * 1.0; if caja >= c: caja -= c; cap_almacen_total += extra; _actualizar_vista()

func _on_ExpandirMiel_pressed():
	var cant = vent_miel.get_node("InputExpandir").value; var c = cant * 0.8; if caja >= c: caja -= c; cap_tienda["miel"] += cant; _actualizar_vista()

func _on_ExpandirPeriodicos_pressed():
	var cant = vent_periodicos.get_node("InputExpandir").value; var c = cant * 0.6; if caja >= c: caja -= c; cap_tienda["papel"] += cant; _actualizar_vista()

func _on_GuardarPedidosAlmacen_pressed():
	almacen_orders_locked = true; for p in almacen_row_widgets: almacen_row_widgets[p].pedido.editable = false

func _on_ModificarPedidosAlmacen_pressed():
	almacen_orders_locked = false; for p in almacen_row_widgets: almacen_row_widgets[p].pedido.editable = true

func _on_AnalizarDemanda_pressed():
	vent_desarrollo.popup_centered()
	txt_desarrollo.text = "Miel: Nivel %d -> ~%d uds\nPapel: Nivel %d -> ~%d uds" % [nivel_calidad["miel"], _calcular_demanda_producto("miel"), nivel_calidad["papel"], _calcular_demanda_producto("papel")]

func _on_AlmacenExpandInput_value_changed(_value):
	$UI/VentanaAlmacen/Root/Bottom/BtnExpandirAlmacen.disabled = false
