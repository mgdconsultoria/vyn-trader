"""
Average True Range (ATR).
Define volatilidade no 5m e distância de stop loss.
"""

from __future__ import annotations

from decimal import Decimal

import polars as pl

from indicators.base import candles_para_dataframe, ultimo_decimal
from storage.models import MarketCandle


def calcular_atr(candles: list[MarketCandle], periodo: int = 14) -> Decimal | None:
    """ATR para dimensionamento de stop e filtro de volatilidade."""
    df = candles_para_dataframe(candles)
    if len(df) < periodo + 1:
        return None

    high = df["maxima"]
    low = df["minima"]
    close = df["fechamento"]
    prev_close = close.shift(1)

    tr1 = high - low
    tr2 = (high - prev_close).abs()
    tr3 = (low - prev_close).abs()
    tr = pl.max_horizontal(tr1, tr2, tr3)
    atr = tr.ewm_mean(span=periodo, adjust=False)
    return ultimo_decimal(atr[-1])
