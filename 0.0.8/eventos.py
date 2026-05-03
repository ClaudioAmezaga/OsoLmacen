from __future__ import annotations
from dataclasses import dataclass, asdict
from typing import Dict, Optional


@dataclass
class Evento:
    """
    Evento multiplicativo simple sobre la demanda.
    - Si 'producto_objetivo' es None, aplica a cualquier producto que lo consulte.
    - Si no es None, solo afecta a ese producto (p.ej. publicidad para 'miel').
    """
    nombre: str
    inicio: int
    duracion: int
    multiplicador: float
    producto_objetivo: Optional[str] = None  # p.ej. "miel", "papel", etc.

    def activo(self, semana: int, producto: Optional[str] = None) -> bool:
        if not (self.inicio <= semana <= self.inicio + self.duracion - 1):
            return False
        if self.producto_objetivo is None:
            return True
        return producto == self.producto_objetivo

    @property
    def fin(self) -> int:
        return self.inicio + self.duracion - 1

    def info(self) -> Dict:
        return asdict(self)


@dataclass
class FestivalMiel(Evento):
    """Convenience para configurar el Festival de la Miel."""
    def __init__(self, inicio: int = 10, duracion: int = 5, multiplicador: float = 1.30):
        super().__init__(
            nombre="Festival de la miel",
            inicio=inicio,
            duracion=duracion,
            multiplicador=multiplicador,
            producto_objetivo="miel"
        )


@dataclass
class PublicidadFantasma(Evento):
    """
    Evento de 1 semana generado por la tienda de periódicos,
    que impacta la demanda del 'producto_objetivo' en la SEMANA SIGUIENTE.
    """
    def __init__(self, semana_siguiente: int, multiplicador: float, producto_objetivo: str):
        super().__init__(
            nombre="Publicidad (efecto diferido)",
            inicio=semana_siguiente,
            duracion=1,
            multiplicador=multiplicador,
            producto_objetivo=producto_objetivo
        )
