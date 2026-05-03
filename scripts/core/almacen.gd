extends Reference
class_name AlmacenMultiProducto

var capacidad_total = 200
var stock_almacen = {"miel": 50, "papel": 50}
var stock_tienda = {"miel": 20, "papel": 20}
var cap_tienda = {"miel": 100, "papel": 100}

func capacidad_ocupada() -> int:
	var total = 0
	for v in stock_almacen.values():
		total += max(0, int(v))
	return total

func capacidad_libre() -> int:
	return int(max(0, capacidad_total - capacidad_ocupada()))

func snapshot() -> Dictionary:
	return {
		"cap_total": capacidad_total,
		"libre": capacidad_libre(),
		"stock_almacen": stock_almacen.duplicate(true),
		"stock_tienda": stock_tienda.duplicate(true),
		"cap_tienda": cap_tienda.duplicate(true),
	}

func previsualizar_envio(producto: String, cantidad: int) -> int:
	var cant = max(0, int(cantidad))
	var disp_alm = int(stock_almacen.get(producto, 0))
	var en_tienda = int(stock_tienda.get(producto, 0))
	var lim_tienda = int(cap_tienda.get(producto, 0))
	var espacio = max(0, lim_tienda - en_tienda)
	return int(min(cant, min(disp_alm, espacio)))

func ejecutar_envio(producto: String, cantidad: int) -> int:
	var real = previsualizar_envio(producto, cantidad)
	if real <= 0:
		return 0
	stock_almacen[producto] = int(stock_almacen.get(producto, 0)) - real
	stock_tienda[producto] = int(stock_tienda.get(producto, 0)) + real
	return real

func previsualizar_pedido(producto: String, cantidad: int) -> Dictionary:
	var cant = max(0, int(cantidad))
	var espacio = capacidad_libre()
	return {"cabe": cant <= espacio, "espacio": espacio}

func pedir(producto: String, cantidad: int) -> int:
	var cant = max(0, int(cantidad))
	var pre = previsualizar_pedido(producto, cant)
	if not pre["cabe"]:
		push_error("No cabe el pedido de %s unidades de '%s'. Espacio libre: %s." % [cant, producto, pre["espacio"]])
		return 0
	stock_almacen[producto] = int(stock_almacen.get(producto, 0)) + cant
	return cant

func vender(producto: String, demanda: int) -> int:
	var d = max(0, int(demanda))
	var disp = int(stock_tienda.get(producto, 0))
	var ventas = min(d, disp)
	stock_tienda[producto] = max(0, disp - ventas)
	return int(ventas)

func ampliar_capacidad(unidades: int) -> int:
	capacidad_total += max(0, int(unidades))
	return capacidad_total

func expandir_tienda(producto: String, unidades: int) -> int:
	var u = max(0, int(unidades))
	cap_tienda[producto] = int(cap_tienda.get(producto, 0)) + u
	return int(cap_tienda[producto])
