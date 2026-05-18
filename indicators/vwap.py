"""
Volume Weighted Average Price (VWAP).
Preço acima do VWAP favorece viés LONG; abaixo favorece SHORT.
"""

from __future__ import annotations

from decimal import Decimal

from indicators.base import candles_para_dataframe, ultimo_decimal
from storage.models import MarketCandle


def calcular_vwap(candles: list[MarketCandle]) -> Decimal | None:
    """VWAP acumulado na janela de candles fornecida."""
    df = candles_para_dataframe(candles)
    if df.is_empty():
        return None

    preco_tipico = (df["maxima"] + df["minima"] + df["fechamento"]) / 3
    volume = df["volume"]
    soma_pv = (preco_tipico * volume).sum()
    soma_v = volume.sum()
    if soma_v == 0:
        return None
    return ultimo_decimal(soma_pv / soma_v)
