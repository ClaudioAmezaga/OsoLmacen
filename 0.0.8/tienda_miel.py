from __future__ import annotations
import math
import random
from dataclasses import dataclass
from typing import Dict, List, Optional
from eventos import Evento


@dataclass
class DemandaConfigMiel:
    """
    Demanda base escalonada por nivel y volatilidad.
    Tendencia solo a nivel 4 (+200/año ≈ +3.333 por semana).
    """
    media_por_nivel: Dict[int, float] = None
    sigma_por_nivel: Dict[int, float] = None
    tendencia_por_semana: float = 200.0 / 60.0  # activo solo en nivel 4

    def __post_init__(self):
        if self.media_por_nivel is None:
            self.media_por_nivel = {1: 50.0, 2: 150.0, 3: 350.0, 4: 350.0}
        if self.sigma_por_nivel is None:
            self.sigma_por_nivel = {1: 15.0, 2: 20.0, 3: 25.0, 4: 25.0}


class TiendaMiel:
    """
    Lógica de la tienda de miel (producto durable).
    - Precio editable solo a partir de nivel >= 3
    - Estacionalidad (60 semanas -> 15 por estación)
    - Eventos multiplicativos (Festival, publicidad fantasma, etc.)
    - Tendencia en nivel 4
    - Registro detallado para debug
    """

    ESTACIONES = ("Primavera", "Verano", "Otoño", "Invierno")
    MULT_ESTACION = (1.00, 1.10, 1.20, 0.90)

    def __init__(self,
                 precio_inicial: float = 10.0,
                 alpha_precio: float = 0.02,
                 config: Optional[DemandaConfigMiel] = None):
        self.producto = "miel"
        self._precio: float = float(precio_inicial)
        self.alpha_precio: float = float(alpha_precio)

        self.nivel_calidad: int = 1
        self._sem_tendencia: int = 0
        self.config = config or DemandaConfigMiel()

        self.historial: List[Dict] = []

    # --------------------- PRECIO ---------------------
    @property
    def precio(self) -> float:
        return self._precio

    def set_precio(self, nuevo: Optional[float]) -> float:
        if nuevo is None:
            return self._precio
        if self.nivel_calidad < 3:
            return self._precio
        try:
            p = float(nuevo)
            self._precio = max(0.0, p)
        except (TypeError, ValueError):
            pass
        return self._precio

    # --------------------- CALIDAD ---------------------
    def mejorar_calidad(self) -> int:
        if self.nivel_calidad < 4:
            self.nivel_calidad += 1
        if self.nivel_calidad >= 4:
            self._sem_tendencia += 1
        return self.nivel_calidad

    # ----------------- ESTACIONALIDAD -----------------
    @staticmethod
    def _estacion_idx(semana: int) -> int:
        semana_en_anio = ((semana - 1) % 60) + 1
        return (semana_en_anio - 1) // 15

    def _aplicar_estacionalidad(self, demanda: float, semana: int):
        idx = self._estacion_idx(semana)
        mult = float(self.MULT_ESTACION[idx])
        estacion = self.ESTACIONES[idx]
        return demanda * mult, mult, estacion

    def Estaciones(self, idx: int) -> str:
        """Compatibilidad con la UI: devuelve el nombre de la estación por índice."""
        return self.ESTACIONES[idx]

    # ------------------- DEMANDA ----------------------
    def calcular_demanda(self, semana: int, eventos: List[Evento], debug: bool = False) -> Dict:
        # 1) Base
        media = self.config.media_por_nivel[self.nivel_calidad]
        sigma = self.config.sigma_por_nivel[self.nivel_calidad]
        base = max(0.0, random.gauss(media, sigma))

        # 2) Estacionalidad
        d_est, mult_est, estacion = self._aplicar_estacionalidad(base, semana)

        # 3) Eventos
        d_evt = d_est
        mult_evt = 1.0
        eventos_activos = []

        for ev in eventos:
            if ev.activo(semana, producto=self.producto):
                d_evt *= ev.multiplicador
                mult_evt *= ev.multiplicador
                eventos_activos.append(ev.nombre)

        # 4) Tendencia (nivel 4)
        incremento = 0.0
        if self.nivel_calidad >= 4:
            incremento = self.config.tendencia_por_semana * self._sem_tendencia
            d_evt += incremento
            self._sem_tendencia += 1

        # 5) Precio (elasticidad)
        d_pre = d_evt * math.exp(-self.alpha_precio * self._precio)

        demanda_final = max(0.0, d_pre)

        if debug:
            return {
                "nivel_calidad": self.nivel_calidad,
                "semana": semana,

                "media": media,
                "sigma": sigma,
                "base": base,

                "estacion": estacion,
                "mult_estacion": mult_est,
                "post_estacionalidad": d_est,

                "eventos_activos": eventos_activos,
                "mult_eventos": mult_evt,
                "post_eventos": d_evt,

                "incremento_tendencia": incremento,
                "precio": self._precio,
                "post_precio": d_pre,

                "demanda": demanda_final,
            }

        return {"demanda": demanda_final}

    # ----------------- REGISTRO -----------------------
    def registrar_semana(self, payload: Dict) -> None:
        self.historial.append(dict(payload))

    def snapshot(self) -> Dict:
        return {
            "producto": self.producto,
            "precio": self._precio,
            "nivel_calidad": self.nivel_calidad,
            "tendencia_activa": self.nivel_calidad >= 4,
            "sem_tend": self._sem_tendencia,
        }
