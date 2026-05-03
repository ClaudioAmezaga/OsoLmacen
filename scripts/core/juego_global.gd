extends Reference
class_name JuegoGlobal

const AlmacenClass = preload("res://scripts/core/almacen.gd")
const EventoModule = preload("res://scripts/core/evento.gd")
const TiendaMielClass = preload("res://scripts/core/tienda_miel.gd")
const TiendaPeriodicosClass = preload("res://scripts/core/tienda_periodicos.gd")

var semana = 1
var anio = 1
var caja = 100.0

var almacen = null
var t_miel = null
var t_paper = null

var eventos_persistentes = []
var eventos_diferidos = []

var costes = {
	"compra": {"miel": 2.0, "papel": 0.5},
	"transporte": {"miel": 0.2, "papel": 0.1},
	"holding": {"miel": 0.01, "papel": 0.005},
	"publicidad_bloque": 0.5,
	"impresion_por_periodico": 0.2,
	"coste_expandir_almacen_por_unidad": 1.0,
	"coste_expandir_tienda_por_unidad": {"miel": 0.8, "papel": 0.6},
}

var decisiones = {
	"miel": {"envio": 0, "pedido": 0, "precio": null},
	"papel": {"envio": 0, "pedido": 0, "precio": null, "bloques_publi": 0, "producto_objetivo": "miel"},
}

var historial = []

func _init() -> void:
	almacen = AlmacenClass.new()
	t_miel = TiendaMielClass.new()
	t_paper = TiendaPeriodicosClass.new()
	eventos_persistentes = [
		EventoModule.new("Festival de la miel", 10, 5, 1.30, "miel")
	]

func _eventos_activos() -> Array:
	var out = []
	out.append_array(eventos_persistentes)
	out.append_array(eventos_diferidos)
	return out

func _eventos_para_producto(producto: String) -> Array:
	var out = []
	for e in _eventos_activos():
		if e.activo(semana, producto):
			out.append(e)
	return out

func get_eventos() -> Array:
	return _eventos_activos()

func obtener_estacion() -> String:
	var semana_en_anio = int((semana - 1) % 60) + 1
	var idx = int((semana_en_anio - 1) / 15)
	return ["Primavera", "Verano", "Otono", "Invierno"][idx]

func planificar_miel(envio: int, pedido: int, precio) -> void:
	decisiones["miel"]["envio"] = max(0, int(envio))
	decisiones["miel"]["pedido"] = max(0, int(pedido))
	decisiones["miel"]["precio"] = precio

func planificar_periodicos(envio_papel: int, pedido_papel: int, precio_periodico, bloques_publi: int, producto_objetivo := "miel") -> void:
	decisiones["papel"]["envio"] = max(0, int(envio_papel))
	decisiones["papel"]["pedido"] = max(0, int(pedido_papel))
	decisiones["papel"]["precio"] = precio_periodico
	decisiones["papel"]["bloques_publi"] = max(0, int(bloques_publi))
	decisiones["papel"]["producto_objetivo"] = producto_objetivo

func avanzar_semana() -> Dictionary:
	t_miel.set_precio(decisiones["miel"]["precio"])
	t_paper.set_precio(decisiones["papel"]["precio"])
	t_paper.fijar_publicidad(decisiones["papel"]["bloques_publi"], decisiones["papel"]["producto_objetivo"])

	var envio_miel = int(decisiones["miel"]["envio"])
	var envio_papel = int(decisiones["papel"]["envio"])
	var pedido_miel = max(0, int(decisiones["miel"]["pedido"]))
	var pedido_papel = max(0, int(decisiones["papel"]["pedido"]))
	var pedido_total = pedido_miel + pedido_papel

	if pedido_total > almacen.capacidad_libre():
		push_error("Pedidos exceden la capacidad del almacen.")
		return {}

	almacen.pedir("miel", pedido_miel)
	almacen.pedir("papel", pedido_papel)
	envio_miel = almacen.ejecutar_envio("miel", envio_miel)
	envio_papel = almacen.ejecutar_envio("papel", envio_papel)

	var demanda_miel = t_miel.calcular_demanda(semana, _eventos_para_producto("miel"))
	var demanda_papel = t_paper.calcular_demanda(semana, _eventos_para_producto("papel"))

	var ventas_miel = almacen.vender("miel", int(demanda_miel["demanda"]))
	var ventas_papel = almacen.vender("papel", int(demanda_papel["demanda"]))

	var unmet_miel = max(0, int(demanda_miel["demanda"]) - ventas_miel)
	var unmet_papel = max(0, int(demanda_papel["demanda"]) - ventas_papel)

	if int(almacen.stock_tienda.get("papel", 0)) > 0:
		almacen.stock_tienda["papel"] = 0

	var ingresos_miel = ventas_miel * t_miel.get_precio()
	var ingresos_papel = ventas_papel * t_paper.get_precio()

	var coste_compra = pedido_miel * costes["compra"]["miel"] + pedido_papel * costes["compra"]["papel"]
	var coste_transporte = envio_miel * costes["transporte"]["miel"] + envio_papel * costes["transporte"]["papel"]
	var coste_hold_total = 0.0
	for p in almacen.stock_tienda.keys():
		coste_hold_total += float(almacen.stock_tienda[p]) * float(costes["holding"].get(p, 0.0))
	var coste_impresion = ventas_papel * costes["impresion_por_periodico"]
	var coste_publicidad = t_paper.bloques_usados * costes["publicidad_bloque"]

	var costes_totales = coste_compra + coste_transporte + coste_hold_total + coste_impresion + coste_publicidad
	var beneficio = ingresos_miel + ingresos_papel - costes_totales
	caja += beneficio

	var ev_publi = t_paper.generar_evento_publicidad(semana, ventas_papel)
	if ev_publi != null:
		var nuevos = []
		for e in eventos_diferidos:
			var duplicado = str(e.nombre).begins_with("Publicidad") and e.inicio == ev_publi.inicio and e.producto_objetivo == ev_publi.producto_objetivo
			if not duplicado:
				nuevos.append(e)
		eventos_diferidos = nuevos
		eventos_diferidos.append(ev_publi)

	var reg_miel = {
		"tienda": "miel",
		"tipo": "miel",
		"semana": semana,
		"anio": anio,
		"pedido": pedido_miel,
		"envio": envio_miel,
		"demanda": int(demanda_miel["demanda"]),
		"ventas": ventas_miel,
		"unmet": unmet_miel,
		"precio": t_miel.get_precio(),
		"ingresos": ingresos_miel,
		"stock_tienda": int(almacen.stock_tienda.get("miel", 0)),
		"caja": caja,
	}
	reg_miel["coste_pedido"] = pedido_miel * costes["compra"]["miel"]
	reg_miel["coste_envio"] = envio_miel * costes["transporte"]["miel"]
	reg_miel["coste_almacen"] = int(almacen.stock_tienda.get("miel", 0)) * costes["holding"]["miel"]
	reg_miel["coste_total"] = reg_miel["coste_pedido"] + reg_miel["coste_envio"] + reg_miel["coste_almacen"]

	var reg_paper = {
		"tienda": "periodicos",
		"tipo": "periodicos",
		"semana": semana,
		"anio": anio,
		"pedido": pedido_papel,
		"envio": envio_papel,
		"demanda": int(demanda_papel["demanda"]),
		"ventas": ventas_papel,
		"unmet": unmet_papel,
		"precio": t_paper.get_precio(),
		"ingresos": ingresos_papel,
		"publi_bloques": t_paper.bloques_usados,
		"publi_target": t_paper.producto_objetivo,
		"stock_tienda": int(almacen.stock_tienda.get("papel", 0)),
		"caja": caja,
	}
	reg_paper["coste_pedido"] = pedido_papel * costes["compra"]["papel"]
	reg_paper["coste_envio"] = envio_papel * costes["transporte"]["papel"]
	reg_paper["coste_almacen"] = reg_paper["stock_tienda"] * costes["holding"]["papel"]
	reg_paper["coste_impresion"] = coste_impresion
	reg_paper["coste_publicidad"] = coste_publicidad
	reg_paper["coste_total"] = reg_paper["coste_pedido"] + reg_paper["coste_envio"] + reg_paper["coste_almacen"] + reg_paper["coste_impresion"] + reg_paper["coste_publicidad"]
	reg_paper["coste_total_semanal"] = reg_miel["coste_total"] + reg_paper["coste_total"]

	historial.append(reg_miel)
	historial.append(reg_paper)

	var resumen = {
		"semana": semana,
		"anio": anio,
		"profit_miel": ingresos_miel - reg_miel["coste_total"],
		"profit_periodicos": ingresos_papel - reg_paper["coste_total"],
		"profit_total": beneficio,
		"caja": caja,
	}

	semana += 1
	if semana > 60:
		semana = 1
		anio += 1

	decisiones["miel"] = {"envio": 0, "pedido": 0, "precio": null}
	decisiones["papel"] = {"envio": 0, "pedido": 0, "precio": null, "bloques_publi": 0, "producto_objetivo": "miel"}

	return {
		"miel": reg_miel,
		"periodicos": reg_paper,
		"resumen": resumen,
		"costes": {
			"compra": coste_compra,
			"transporte": coste_transporte,
			"holding": coste_hold_total,
			"impresion": coste_impresion,
			"publicidad": coste_publicidad,
		}
	}

func snapshot_global() -> Dictionary:
	return {
		"semana": semana,
		"anio": anio,
		"caja": caja,
		"almacen": almacen.snapshot(),
		"miel": t_miel.snapshot(),
		"periodicos": t_paper.snapshot(),
	}

func resumen_historial(ultimas := 10) -> Array:
	var start = max(0, historial.size() - int(ultimas))
	return historial.slice(start, historial.size())
