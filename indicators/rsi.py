"""
Índice de Força Relativa (RSI).
Usado no timeframe 1m como gatilho de entrada.
"""

from __future__ import annotations

from decimal import Decimal

import polars as pl

from indicators.base import candles_para_dataframe, ultimo_decimal
from storage.models import MarketCandle


def calcular_rsi(candles: list[MarketCandle], periodo: int = 14) -> Decimal | None:
    """
    Calcula RSI clássico via médias de ganhos/perdas.
    LONG: preferência quando RSI cruza acima de 40 após sobrevenda.
    """
    df = candles_para_dataframe(candles)
    if len(df) < periodo + 1:
        return None

    delta = df["fechamento"].diff()
    ganhos = delta.clip(lower_bound=0)
    perdas = (-delta).clip(lower_bound=0)

    media_ganhos = ganhos.ewm_mean(span=periodo, adjust=False)
    media_perdas = perdas.ewm_mean(span=periodo, adjust=False)

    rs = media_ganhos / media_perdas.replace(0, 1e-10)
    rsi = 100 - (100 / (1 + rs))
    return ultimo_decimal(rsi[-1])
