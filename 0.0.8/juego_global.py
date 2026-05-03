from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from almacen import AlmacenMultiProducto
from eventos import Evento, FestivalMiel
from tienda_miel import TiendaMiel
from tienda_periodicos import TiendaPeriodicos


@dataclass
class Costes:
    compra: Dict[str, float] = field(default_factory=lambda: {"miel": 2.0, "papel": 0.5})
    transporte: Dict[str, float] = field(default_factory=lambda: {"miel": 0.2, "papel": 0.1})
    holding: Dict[str, float] = field(default_factory=lambda: {"miel": 0.01, "papel": 0.005})
    publicidad_bloque: float = 0.5
    impresion_por_periodico: float = 0.2
    coste_expandir_almacen_por_unidad: float = 1.0
    coste_expandir_tienda_por_unidad: Dict[str, float] = field(default_factory=lambda: {"miel": 0.8, "papel": 0.6})


class JuegoGlobal:
    def __init__(self):
        self.semana: int = 1
        self.anio: int = 1
        self.caja: float = 100.0

        self.almacen = AlmacenMultiProducto()
        self.t_miel = TiendaMiel()
        self.t_paper = TiendaPeriodicos()

        self.eventos_persistentes: List[Evento] = [
            FestivalMiel(inicio=10, duracion=5, multiplicador=1.30)
        ]
        self.eventos_diferidos: List[Evento] = []

        self.costes = Costes()

        self.decisiones: Dict[str, Dict] = {
            "miel":  {"envio": 0, "pedido": 0, "precio": None},
            "papel": {"envio": 0, "pedido": 0, "precio": None,
                      "bloques_publi": 0, "producto_objetivo": "miel"},
        }

        self.historial: List[Dict] = []

    # ============================
    # Utilidades
    # ============================

    def _eventos_activos(self) -> List[Evento]:
        return list(self.eventos_persistentes) + list(self.eventos_diferidos)

    def _eventos_para_producto(self, producto: str) -> List[Evento]:
        return [e for e in self._eventos_activos() if e.activo(self.semana, producto)]

    @property
    def eventos(self):
        return self._eventos_activos()

    def obtener_estacion(self) -> str:
        semana_en_anio = ((self.semana - 1) % 60) + 1
        idx = (semana_en_anio - 1) // 15
        return ("Primavera", "Verano", "Otoño", "Invierno")[idx]

    # ============================
    # Entradas del jugador
    # ============================

    def planificar_miel(self, envio: int, pedido: int, precio: Optional[float]) -> None:
        self.decisiones["miel"].update({
            "envio": max(0, int(envio)),
            "pedido": max(0, int(pedido)),
            "precio": precio,
        })

    def planificar_periodicos(self, envio_papel: int, pedido_papel: int,
                              precio_periodico: Optional[float],
                              bloques_publi: int,
                              producto_objetivo: Optional[str] = "miel") -> None:

        self.decisiones["papel"].update({
            "envio": max(0, int(envio_papel)),
            "pedido": max(0, int(pedido_papel)),
            "precio": precio_periodico,
            "bloques_publi": max(0, int(bloques_publi)),
            "producto_objetivo": producto_objetivo or "miel",
        })

    # ============================
    # Núcleo semanal
    # ============================

    def avanzar_semana(self) -> Dict:

        # --- 1) Precios ---
        self.t_miel.set_precio(self.decisiones["miel"]["precio"])
        self.t_paper.set_precio(self.decisiones["papel"]["precio"])
        self.t_paper.fijar_publicidad(self.decisiones["papel"]["bloques_publi"],
                                      self.decisiones["papel"]["producto_objetivo"])

        # --- 2) Envíos desde almacén a tienda ---
        envio_miel  = self.decisiones["miel"]["envio"]
        envio_papel = self.decisiones["papel"]["envio"]

        # --- 3) Pedidos al proveedor ---
        pedido_miel  = max(0, int(self.decisiones["miel"]["pedido"]))
        pedido_papel = max(0, int(self.decisiones["papel"]["pedido"]))

        pedido_total = pedido_miel + pedido_papel
        espacio_libre = self.almacen.capacidad_libre()

        if pedido_total > espacio_libre:
            raise ValueError("Pedidos exceden la capacidad del almacén.")

        self.almacen.pedir("miel", pedido_miel)
        self.almacen.pedir("papel", pedido_papel)

        # --- 4) Demanda y ventas ---
        demanda_miel  = self.t_miel.calcular_demanda(self.semana,  self._eventos_para_producto("miel"))
        demanda_papel = self.t_paper.calcular_demanda(self.semana, self._eventos_para_producto("papel"))

        ventas_miel  = self.almacen.vender("miel",  demanda_miel["demanda"])
        ventas_papel = self.almacen.vender("papel", demanda_papel["demanda"])

        unmet_miel  = max(0, demanda_miel["demanda"]  - ventas_miel)
        unmet_papel = max(0, demanda_papel["demanda"] - ventas_papel)

        # --- 5) Perecederos (periódicos) ---
        if self.almacen.stock_tienda.get("papel", 0) > 0:
            self.almacen.stock_tienda["papel"] = 0

        # --- 6) Ingresos ---
        ingresos_miel  = ventas_miel  * self.t_miel.precio
        ingresos_papel = ventas_papel * self.t_paper.precio

        # --- 7) Costes globales (solo se usan en resumen) ---
        coste_compra = (
            pedido_miel  * self.costes.compra["miel"] +
            pedido_papel * self.costes.compra["papel"]
        )

        coste_transporte = (
            envio_miel  * self.costes.transporte["miel"] +
            envio_papel * self.costes.transporte["papel"]
        )

        coste_hold_total = sum(
            q * self.costes.holding.get(p, 0)
            for p, q in self.almacen.stock_tienda.items()
        )

        coste_impresion  = ventas_papel * self.costes.impresion_por_periodico
        coste_publicidad = self.t_paper.bloques_usados * self.costes.publicidad_bloque

        # --- 8) Beneficio total ---
        costes_totales = (
            coste_compra + coste_transporte + coste_hold_total +
            coste_impresion + coste_publicidad
        )
        beneficio = ingresos_miel + ingresos_papel - costes_totales
        self.caja += beneficio

        # --- 9) Eventos de publicidad diferida ---
        ev_publi = self.t_paper.generar_evento_publicidad(self.semana, ventas_papel)
        if ev_publi:
            self.eventos_diferidos = [
                e for e in self.eventos_diferidos
                    if not (e.nombre.startswith("Publicidad")
                        and e.inicio == ev_publi.inicio
                        and e.producto_objetivo == ev_publi.producto_objetivo)
            ]
            self.eventos_diferidos.append(ev_publi)

        # --- 10) Registro semanal MIEL ---
        reg_miel = dict(
            tienda="miel",
            tipo="miel",
            semana=self.semana,
            anio=self.anio,
            pedido=pedido_miel,
            envio=envio_miel,
            demanda=demanda_miel["demanda"],
            ventas=ventas_miel,
            unmet=unmet_miel,
            precio=self.t_miel.precio,
            ingresos=ingresos_miel,
            stock_tienda=self.almacen.stock_tienda.get("miel", 0),
            caja=self.caja,
        )

        
        
        reg_miel["pedido"] = pedido_miel
        reg_miel["envio"] = envio_miel
        reg_miel["ventas"] = ventas_miel

        reg_miel["coste_pedido"]  = pedido_miel * self.costes.compra["miel"]
        reg_miel["coste_envio"]   = envio_miel  * self.costes.transporte["miel"]

        stock_miel_tienda = self.almacen.stock_tienda.get("miel", 0)
        reg_miel["coste_almacen"] = stock_miel_tienda * self.costes.holding["miel"]

        reg_miel["coste_total"] = (
            reg_miel["coste_pedido"] +
            reg_miel["coste_envio"] +
            reg_miel["coste_almacen"]
        )


        # --- 11) Registro semanal PERIÓDICOS ---
        reg_paper = dict(
            tienda="periodicos",
            tipo="periodicos",
            semana=self.semana,
            anio=self.anio,
            pedido=pedido_papel,
            envio=envio_papel,
            demanda=demanda_papel["demanda"],
            ventas=ventas_papel,
            unmet=unmet_papel,
            precio=self.t_paper.precio,
            ingresos=ingresos_papel,
            publi_bloques=self.t_paper.bloques_usados,
            publi_target=self.t_paper.producto_objetivo,
            stock_tienda=self.almacen.stock_tienda.get("papel", 0),
            caja=self.caja,
        )

        
        reg_paper["pedido"] = pedido_papel
        reg_paper["envio"] = envio_papel
        reg_paper["ventas"] = ventas_papel
        reg_paper["coste_pedido"]      = pedido_papel * self.costes.compra["papel"]
        reg_paper["coste_envio"]       = envio_papel * self.costes.transporte["papel"]
        stock_papel_tienda = self.almacen.stock_tienda.get("papel", 0)
        reg_paper["coste_almacen"]     = reg_paper["stock_tienda"] * self.costes.holding["papel"]
        reg_paper["coste_impresion"]   = coste_impresion
        reg_paper["coste_publicidad"]  = coste_publicidad

        reg_paper["coste_total"] = (
            reg_paper["coste_pedido"] +
            reg_paper["coste_envio"] +
            reg_paper["coste_almacen"] +
            reg_paper["coste_impresion"] +
            reg_paper["coste_publicidad"]
        )
    
        # --- 12) Total semanal ---
        coste_total_semanal = reg_miel["coste_total"] + reg_paper["coste_total"]
        reg_paper["coste_total_semanal"] = coste_total_semanal

        # Guardar historial
        self.historial.append(reg_miel)
        self.historial.append(reg_paper)

        # --- 13) Resumen financiero ---
        resumen = dict(
            semana=self.semana,
            anio=self.anio,
            profit_miel = ingresos_miel  - reg_miel["coste_total"],
            profit_periodicos = ingresos_papel - reg_paper["coste_total"],
            profit_total = beneficio,
            caja=self.caja,
        )

        # --- 14) Avanzar calendario ---
        self.semana += 1
        if self.semana > 60:
            self.semana = 1
            self.anio += 1

        self.decisiones["miel"].update({"envio": 0, "pedido": 0, "precio": None})
        self.decisiones["papel"].update({"envio": 0, "pedido": 0, "precio": None, "bloques_publi": 0})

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


    def snapshot_global(self) -> Dict:
        return {
            "semana": self.semana,
            "anio": self.anio,
            "caja": self.caja,
            "almacen": self.almacen.snapshot(),
            "miel": self.t_miel.snapshot(),
            "periodicos": self.t_paper.snapshot(),
        }

    def resumen_historial(self, ultimas: int = 10) -> List[Dict]:
        return self.historial[-ultimas:]
