extends Reference
class_name TiendaMiel

const ESTACIONES = ["Primavera", "Verano", "Otono", "Invierno"]
const MULT_ESTACION = [1.00, 1.10, 1.20, 0.90]

var producto = "miel"
var _precio = 10.0
var alpha_precio = 0.02
var nivel_calidad = 1
var _sem_tendencia = 0
var historial = []

var media_por_nivel = {1: 50.0, 2: 150.0, 3: 350.0, 4: 350.0}
var sigma_por_nivel = {1: 15.0, 2: 20.0, 3: 25.0, 4: 25.0}
var tendencia_por_semana = 200.0 / 60.0

func _init(precio_inicial := 10.0, p_alpha_precio := 0.02) -> void:
	_precio = float(precio_inicial)
	alpha_precio = float(p_alpha_precio)

func get_precio() -> float:
	return _precio

func set_precio(nuevo) -> float:
	if nuevo == null:
		return _precio
	if nivel_calidad < 3:
		return _precio
	_precio = max(0.0, float(nuevo))
	return _precio

func mejorar_calidad() -> int:
	if nivel_calidad < 4:
		nivel_calidad += 1
	if nivel_calidad >= 4:
		_sem_tendencia += 1
	return nivel_calidad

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
	var z0 = sqrt(-2.0 * log(u1)) * cos(2.0 * PI * u2)
	return media + z0 * sigma

func calcular_demanda(semana: int, eventos: Array, debug := false) -> Dictionary:
	var media = float(media_por_nivel.get(nivel_calidad, 50.0))
	var sigma = float(sigma_por_nivel.get(nivel_calidad, 15.0))
	var base = max(0.0, _gauss(media, sigma))

	var est = _aplicar_estacionalidad(base, semana)
	var d_evt = float(est["demanda"])
	var mult_evt = 1.0
	var eventos_activos = []

	for ev in eventos:
		if ev.activo(semana, producto):
			d_evt *= float(ev.multiplicador)
			mult_evt *= float(ev.multiplicador)
			eventos_activos.append(ev.nombre)

	var incremento = 0.0
	if nivel_calidad >= 4:
		incremento = tendencia_por_semana * _sem_tendencia
		d_evt += incremento
		_sem_tendencia += 1

	var d_pre = d_evt * exp(-alpha_precio * _precio)
	var demanda_final = max(0.0, d_pre)

	if debug:
		return {
			"nivel_calidad": nivel_calidad,
			"semana": semana,
			"media": media,
			"sigma": sigma,
			"base": base,
			"estacion": est["estacion"],
			"mult_estacion": est["mult"],
			"post_estacionalidad": est["demanda"],
			"eventos_activos": eventos_activos,
			"mult_eventos": mult_evt,
			"post_eventos": d_evt,
			"incremento_tendencia": incremento,
			"precio": _precio,
			"post_precio": d_pre,
			"demanda": demanda_final,
		}

	return {"demanda": demanda_final}

func snapshot() -> Dictionary:
	return {
		"producto": producto,
		"precio": _precio,
		"nivel_calidad": nivel_calidad,
		"tendencia_activa": nivel_calidad >= 4,
		"sem_tend": _sem_tendencia,
	}
