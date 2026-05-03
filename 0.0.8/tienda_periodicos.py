from __future__ import annotations
import math
import random
from dataclasses import dataclass
from typing import Dict, List, Optional
from eventos import Evento, PublicidadFantasma


# ============================================================
# CONFIGURACIÓN DE DEMANDA
# ============================================================

@dataclass
class DemandaConfigPeriodicos:
    """Parámetros base de demanda por nivel y volatilidad."""
    media_por_nivel: Dict[int, float] = None
    sigma_por_nivel: Dict[int, float] = None
    tendencia_por_semana: float = 200.0 / 60.0  # opcional a nivel 4

    def __post_init__(self):
        if self.media_por_nivel is None:
            self.media_por_nivel = {1: 80.0, 2: 160.0, 3: 300.0, 4: 300.0}
        if self.sigma_por_nivel is None:
            self.sigma_por_nivel = {1: 20.0, 2: 25.0, 3: 30.0, 4: 30.0}


# ============================================================
# TIENDA DE PERIÓDICOS
# ============================================================

class TiendaPeriodicos:
    """
    Producto perecedero (periódicos):
      - Stock de tienda se pierde cada semana si no se vende.
      - Publicidad desbloqueable a nivel 2.
      - Publicidad crea un evento diferido (para semana siguiente).
      - Precio editable solo a partir de nivel >= 4.
    """

    ESTACIONES = ("Primavera", "Verano", "Otoño", "Invierno")
    MULT_ESTACION = (1.00, 1.05, 1.10, 0.95)

    def __init__(self,
                 precio_inicial: float = 2.0,
                 alpha_precio: float = 0.01,
                 config: Optional[DemandaConfigPeriodicos] = None,
                 k_publi: float = 0.03,  # control de la curva logística
                 N0_publi: float = 1000.0):

        self.producto = "papel"
        self._precio: float = float(precio_inicial)
        self.alpha_precio: float = float(alpha_precio)

        self.nivel_calidad: int = 1
        self._sem_tendencia: int = 0
        self.config = config or DemandaConfigPeriodicos()

        # Publicidad (activada a nivel >= 2)
        self.publi_desbloqueada: bool = False
        self.bloques_publicidad_max: int = 0
        self.bloques_usados: int = 0

        self.producto_objetivo: str = "miel"  # default
        self.k_publi = float(k_publi)         # suavidad de la logística
        self.N0_publi = float(N0_publi)       # (no usada ahora)

        self.historial: List[Dict] = []


    # ============================================================
    # PRECIO Y CALIDAD
    # ============================================================

    @property
    def precio(self) -> float:
        return self._precio

    def set_precio(self, nuevo: Optional[float]) -> float:
        if nuevo is None:
            return self._precio
        if self.nivel_calidad < 4:
            return self._precio
        try:
            p = float(nuevo)
            self._precio = max(0.0, p)
        except:
            pass
        return self._precio

    def mejorar_calidad(self) -> int:
        """
        Subir nivel desbloquea:
          - Nivel 2 → publicidad
          - Nivel 4 → tendencia
        """
        if self.nivel_calidad < 4:
            self.nivel_calidad += 1

        if self.nivel_calidad >= 2 and not self.publi_desbloqueada:
            self.publi_desbloqueada = True
            self.bloques_publicidad_max = max(self.bloques_publicidad_max, 50)

        if self.nivel_calidad >= 4:
            self._sem_tendencia += 1

        return self.nivel_calidad


    # ============================================================
    # PUBLICIDAD (DECISIÓN DEL JUGADOR)
    # ============================================================

    def fijar_publicidad(self, bloques: int, producto_objetivo: Optional[str] = None) -> None:
        """Guarda la decisión semanal de publicidad."""
        if not self.publi_desbloqueada:
            self.bloques_usados = 0
            return

        self.bloques_usados = max(0, min(int(bloques), self.bloques_publicidad_max))

        if producto_objetivo:
            self.producto_objetivo = producto_objetivo


    def aplicar_publicidad(self, bloques: int, semana_actual: int):
        """
        Genera evento PublicidadFantasma (para semana siguiente).
        Multiplicador: 1 + logística reescalada → [1, 2]
        """
        if not self.publi_desbloqueada:
            return None

        b = max(0, min(int(bloques), self.bloques_publicidad_max))
        k = self.k_publi

        logistic_raw = 1.0 / (1.0 + math.exp(-k * b))
        logistic_scaled = (logistic_raw - 0.5) / 0.5
        logistic_scaled = max(0.0, min(1.0, logistic_scaled))

        multiplicador = 1.0 + logistic_scaled

        return PublicidadFantasma(
            semana_siguiente=semana_actual + 1,
            multiplicador=multiplicador,
            producto_objetivo=self.producto_objetivo
        )


    # ============================================================
    # (NUEVO) PUBLICIDAD → GENERAR EVENTO DIFERIDO
    # ============================================================

    def generar_evento_publicidad(self, semana_actual: int, ventas_periodicos: int):
        """
        Llamado desde juego_global al terminar la semana.
        Si hay bloques_usados y publicidad desbloqueada, genera el evento.
        """
        if not self.publi_desbloqueada or self.bloques_usados <= 0:
            return None

        b = self.bloques_usados
        k = self.k_publi

        logistic_raw = 1.0 / (1.0 + math.exp(-k * b))
        logistic_scaled = (logistic_raw - 0.5) / 0.5
        logistic_scaled = max(0.0, min(1.0, logistic_scaled))

        multiplicador = 1.0 + logistic_scaled

        return PublicidadFantasma(
            semana_siguiente=semana_actual + 1,
            multiplicador=multiplicador,
            producto_objetivo=self.producto_objetivo
        )


    # ============================================================
    # ESTACIONALIDAD
    # ============================================================

    @staticmethod
    def _estacion_idx(semana: int) -> int:
        semana_en_anio = ((semana - 1) % 60) + 1
        return (semana_en_anio - 1) // 15

    def _aplicar_estacionalidad(self, demanda: float, semana: int):
        idx = self._estacion_idx(semana)
        mult = float(self.MULT_ESTACION[idx])
        estaciones = self.ESTACIONES
        return demanda * mult, mult, estaciones[idx]


    # ============================================================
    # DEMANDA
    # ============================================================

    def calcular_demanda(self, semana: int, eventos: List[Evento]) -> Dict:

        media = self.config.media_por_nivel.get(self.nivel_calidad, 80.0)
        sigma = self.config.sigma_por_nivel.get(self.nivel_calidad, 20.0)
        base = max(0.0, random.gauss(media, sigma))

        d_est, mult_est, estacion = self._aplicar_estacionalidad(base, semana)

        mult_evt = 1.0
        d_evt = d_est
        activos = []

        for ev in eventos:
            if ev.activo(semana, producto=self.producto):
                d_evt *= ev.multiplicador
                mult_evt *= ev.multiplicador
                activos.append(ev.nombre)

        incr = 0.0
        if self.nivel_calidad >= 4:
            incr = self.config.tendencia_por_semana * self._sem_tendencia
            d_evt += incr
            self._sem_tendencia += 1

        d_pre = d_evt * math.exp(-self.alpha_precio * self._precio)
        demanda = max(0, int(round(d_pre)))

        return {
            "semana": semana,
            "estacion": estacion,
            "mult_estacion": mult_est,
            "eventos_activos": activos,
            "mult_eventos": mult_evt,
            "precio": self._precio,
            "nivel_calidad": self.nivel_calidad,
            "base": base,
            "incremento_tendencia": incr,
            "tras_precio": d_pre,
            "demanda": demanda,
        }


    # ============================================================
    # REGISTRO Y SNAPSHOT
    # ============================================================

    def registrar_semana(self, payload: Dict) -> None:
        self.historial.append(dict(payload))

    def snapshot(self) -> Dict:
        return {
            "producto": self.producto,
            "precio": self._precio,
            "nivel_calidad": self.nivel_calidad,
            "publi_on": self.publi_desbloqueada,
            "bloques_max": self.bloques_publicidad_max,
            "bloques_usados": self.bloques_usados,
        }

