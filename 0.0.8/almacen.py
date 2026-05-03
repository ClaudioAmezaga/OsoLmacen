from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, Any, Tuple


@dataclass
class AlmacenMultiProducto:
    """
    Almacén común para múltiples productos, con:
    - Capacidad TOTAL compartida (solo stock en ALMACÉN ocupa espacio).
    - Capacidad de TIENDA por producto (stock_tienda no cuenta a la capacidad total).
    - Validaciones explícitas (no auto-ajusta pedidos).
    - APIs para vista previa (UI) y operaciones de juego.

    Productos admitidos:
      - "miel"
      - "papel"
    """

    capacidad_total: int = 200

    stock_almacen: Dict[str, int] = field(default_factory=lambda: {"miel": 50, "papel": 50})
    stock_tienda: Dict[str, int] = field(default_factory=lambda: {"miel": 20, "papel": 20})
    cap_tienda: Dict[str, int] = field(default_factory=lambda: {"miel": 100, "papel": 100})

    # -------------------------------------------------------------------------
    # CAPACIDAD
    # -------------------------------------------------------------------------
    def capacidad_ocupada(self) -> int:
        """Cantidad total en ALMACÉN que ocupa espacio físico."""
        return sum(max(0, v) for v in self.stock_almacen.values())

    def capacidad_libre(self) -> int:
        return max(0, self.capacidad_total - self.capacidad_ocupada())

    def snapshot(self) -> Dict[str, Any]:
        """Estado completo, usado por UIs."""
        return {
            "cap_total": self.capacidad_total,
            "libre": self.capacidad_libre(),
            "stock_almacen": dict(self.stock_almacen),
            "stock_tienda": dict(self.stock_tienda),
            "cap_tienda": dict(self.cap_tienda),
        }

    # -------------------------------------------------------------------------
    # ENVÍOS: ALMACÉN → TIENDA
    # -------------------------------------------------------------------------
    def previsualizar_envio(self, producto: str, cantidad: int) -> int:
        """
        Devuelve cuánto **se podría enviar** realmente.
        No modifica estado.
        """
        cantidad = max(0, int(cantidad))
        disp_alm = self.stock_almacen.get(producto, 0)
        en_tienda = self.stock_tienda.get(producto, 0)
        lim_tienda = self.cap_tienda.get(producto, 0)

        espacio = max(0, lim_tienda - en_tienda)
        return min(cantidad, disp_alm, espacio)

    def ejecutar_envio(self, producto: str, cantidad: int) -> int:
        real = self.previsualizar_envio(producto, cantidad)
        if real <= 0:
            return 0

        self.stock_almacen[producto] -= real
        self.stock_tienda[producto] += real
        return real

    # -------------------------------------------------------------------------
    # PEDIDOS: PROVEEDOR → ALMACÉN
    # -------------------------------------------------------------------------
    def previsualizar_pedido(self, producto: str, cantidad: int) -> Tuple[bool, int]:
        """
        Devuelve (cabe, espacio_libre). No modifica.
        """
        cantidad = max(0, int(cantidad))
        espacio = self.capacidad_libre()
        return (cantidad <= espacio, espacio)

    def pedir(self, producto: str, cantidad: int) -> int:
        """
        Agrega stock al ALMACÉN. Si no cabe → Error.
        """
        cantidad = max(0, int(cantidad))
        cabe, esp = self.previsualizar_pedido(producto, cantidad)
        if not cabe:
            raise ValueError(
                f"No cabe el pedido de {cantidad} unidades de '{producto}'. "
                f"Espacio libre: {esp}."
            )

        self.stock_almacen[producto] += cantidad
        return cantidad

    # -------------------------------------------------------------------------
    # VENTAS (descarga desde TIENDA)
    # -------------------------------------------------------------------------
    def vender(self, producto: str, demanda: int) -> int:
        """
        Descarga stock desde TIENDA.
        """
        demanda = max(0, int(demanda))
        disp = self.stock_tienda.get(producto, 0)
        ventas = min(demanda, disp)

        self.stock_tienda[producto] = max(0, disp - ventas)
        return ventas

    # -------------------------------------------------------------------------
    # EXPANSIONES: ALMACÉN Y TIENDAS
    # -------------------------------------------------------------------------
    def ampliar_capacidad(self, unidades: int) -> int:
        """
        Amplía capacidad total del ALMACÉN.
        """
        unidades = max(0, int(unidades))
        self.capacidad_total += unidades
        return self.capacidad_total

    def expandir_tienda(self, producto: str, unidades: int) -> int:
        """
        Amplía la capacidad de TIENDA para un producto concreto.
        MUY USADO por:
            - ui_tienda_miel
            - ui_tienda_periodicos
        """
        unidades = max(0, int(unidades))
        self.cap_tienda[producto] = self.cap_tienda.get(producto, 0) + unidades
        return self.cap_tienda[producto]
