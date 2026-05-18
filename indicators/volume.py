"""
Análise de volume relativo.
Confirma rompimentos no timeframe 1m.
"""

from __future__ import annotations

from decimal import Decimal

from indicators.base import candles_para_dataframe
from storage.models import MarketCandle


def calcular_volume_relativo(
    candles: list[MarketCandle],
    periodo_media: int = 20,
) -> float | None:
    """
    Razão entre volume atual e média dos últimos N candles.
    Valor >= 1.2 indica interesse confirmando rompimento.
    """
    df = candles_para_dataframe(candles)
    if len(df) < periodo_media + 1:
        return None

    media = df["volume"][-periodo_media - 1 : -1].mean()
    atual = df["volume"][-1]
    if media == 0:
        return None
    return float(atual / media)
