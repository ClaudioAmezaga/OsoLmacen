extends Reference
class_name TiendaPeriodicos

const ESTACIONES = ["Primavera", "Verano", "Otono", "Invierno"]
const MULT_ESTACION = [1.00, 1.05, 1.10, 0.95]

var producto = "papel"
var _precio = 2.0
var alpha_precio = 0.01
var nivel_calidad = 1
var _sem_tendencia = 0
var historial = []

var media_por_nivel = {1: 80.0, 2: 160.0, 3: 300.0, 4: 300.0}
var sigma_por_nivel = {1: 20.0, 2: 25.0, 3: 30.0, 4: 30.0}
var tendencia_por_semana = 200.0 / 60.0

var publi_desbloqueada = false
var bloques_publicidad_max = 0
var bloques_usados = 0
var producto_objetivo = "miel"
var k_publi = 0.03

func _init(precio_inicial := 2.0, p_alpha_precio := 0.01, p_k_publi := 0.03) -> void:
	_precio = float(precio_inicial)
	alpha_precio = float(p_alpha_precio)
	k_publi = float(p_k_publi)

func get_precio() -> float:
	return _precio

func set_precio(nuevo) -> float:
	if nuevo == null:
		return _precio
	if nivel_calidad < 4:
		return _precio
	_precio = max(0.0, float(nuevo))
	return _precio

func mejorar_calidad() -> int:
	if nivel_calidad < 4:
		nivel_calidad += 1
	if nivel_calidad >= 2 and not publi_desbloqueada:
		publi_desbloqueada = true
		bloques_publicidad_max = max(bloques_publicidad_max, 50)
	if nivel_calidad >= 4:
		_sem_tendencia += 1
	return nivel_calidad

func fijar_publicidad(bloques: int, p_producto_objetivo := "miel") -> void:
	if not publi_desbloqueada:
		bloques_usados = 0
		return
	bloques_usados = clamp(int(bloques), 0, bloques_publicidad_max)
	producto_objetivo = p_producto_objetivo

func _mult_publicidad_por_bloques(bloques: int) -> float:
	var b = clamp(int(bloques), 0, bloques_publicidad_max)
	var logistic_raw = 1.0 / (1.0 + exp(-k_publi * b))
	var logistic_scaled = (logistic_raw - 0.5) / 0.5
	logistic_scaled = clamp(logistic_scaled, 0.0, 1.0)
	return 1.0 + logistic_scaled

func generar_evento_publicidad(semana_actual: int, _ventas_periodicos: int):
	if not publi_desbloqueada or bloques_usados <= 0:
		return null
	var EventoModule = load("res://scripts/core/evento.gd")
	return EventoModule.new(
		"Publicidad (efecto diferido)",
		semana_actual + 1,
		1,
		_mult_publicidad_por_bloques(bloques_usados),
		producto_objetivo
	)

func _estacion_idx(semana: int) -> int:
	var semana_en_anio = int((semana - 1) % 60) + 1
	return int((semana_en_anio - 1) / 15)

func _aplicar_estacionalidad(demanda: float, semana: int) -> Dictionary:
	var idx = _estacion_idx(semana)
	var mult = float(MULT_ESTACION[idx])
	return {"demanda": demanda * mult, "mult": mult, "estacion": ESTACIONES[idx]}

func _gauss(media: float, sigma: float) -> float:
	var u1 = clamp(randf(), 0.0001, 0.9999)
	var u2 = randf()
	var z0 = sqrt(-2.0 * log(u1)) * sin(2.0 * PI * u2)
	return media + z0 * sigma

func calcular_demanda(semana: int, eventos: Array) -> Dictionary:
	var media = float(media_por_nivel.get(nivel_calidad, 80.0))
	var sigma = float(sigma_por_nivel.get(nivel_calidad, 20.0))
	var base = max(0.0, _gauss(media, sigma))

	var est = _aplicar_estacionalidad(base, semana)
	var d_evt = float(est["demanda"])
	var mult_evt = 1.0
	var activos = []

	for ev in eventos:
		if ev.activo(semana, producto):
			d_evt *= float(ev.multiplicador)
			mult_evt *= float(ev.multiplicador)
			activos.append(ev.nombre)

	var incr = 0.0
	if nivel_calidad >= 4:
		incr = tendencia_por_semana * _sem_tendencia
		d_evt += incr
		_sem_tendencia += 1

	var d_pre = d_evt * exp(-alpha_precio * _precio)
	var demanda = max(0, int(round(d_pre)))

	return {
		"semana": semana,
		"estacion": est["estacion"],
		"mult_estacion": est["mult"],
		"eventos_activos": activos,
		"mult_eventos": mult_evt,
		"precio": _precio,
		"nivel_calidad": nivel_calidad,
		"base": base,
		"incremento_tendencia": incr,
		"tras_precio": d_pre,
		"demanda": demanda,
	}

func snapshot() -> Dictionary:
	return {
		"producto": producto,
		"precio": _precio,
		"nivel_calidad": nivel_calidad,
		"publi_on": publi_desbloqueada,
		"bloques_max": bloques_publicidad_max,
		"bloques_usados": bloques_usados,
	}
