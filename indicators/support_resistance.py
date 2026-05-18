"""
Zonas de suporte e resistência por pivôs locais.
Auxilia pullback no 5m e marcação no gráfico.
"""

from __future__ import annotations

from decimal import Decimal

from storage.models import MarketCandle


def calcular_suporte_resistencia(
    candles: list[MarketCandle],
    janela: int = 5,
) -> dict[str, list[Decimal]]:
    """
    Identifica máximas e mínimas locais como zonas S/R.
    Retorna listas de suportes e resistências recentes.
    """
    if len(candles) < janela * 2 + 1:
        return {"suportes": [], "resistencias": []}

    suportes: list[Decimal] = []
    resistencias: list[Decimal] = []

    for i in range(janela, len(candles) - janela):
        segmento = candles[i - janela : i + janela + 1]
        minima = min(c.minima for c in segmento)
        maxima = max(c.maxima for c in segmento)
        atual = candles[i]

        if atual.minima == minima:
            suportes.append(atual.minima)
        if atual.maxima == maxima:
            resistencias.append(atual.maxima)

    return {
        "suportes": suportes[-5:],
        "resistencias": resistencias[-5:],
    }
