extends Reference
class_name Evento

var nombre = ""
var inicio = 1
var duracion = 1
var multiplicador = 1.0
var producto_objetivo = null

func _init(p_nombre := "", p_inicio := 1, p_duracion := 1, p_multiplicador := 1.0, p_producto_objetivo := null) -> void:
	nombre = p_nombre
	inicio = int(p_inicio)
	duracion = int(p_duracion)
	multiplicador = float(p_multiplicador)
	producto_objetivo = p_producto_objetivo

func activo(semana: int, producto = null) -> bool:
	if not (inicio <= semana and semana <= (inicio + duracion - 1)):
		return false
	if producto_objetivo == null:
		return true
	return producto == producto_objetivo

func get_fin() -> int:
	return inicio + duracion - 1

func info() -> Dictionary:
	return {
		"nombre": nombre,
		"inicio": inicio,
		"duracion": duracion,
		"multiplicador": multiplicador,
		"producto_objetivo": producto_objetivo,
	}
