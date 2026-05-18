"""
Médias móveis exponenciais (EMA 9, 21, 200).
Usadas para definir tendência principal no timeframe 15m.
"""

from __future__ import annotations

from decimal import Decimal

import polars as pl

from indicators.base import candles_para_dataframe, ultimo_decimal
from storage.models import MarketCandle


def calcular_emas(
    candles: list[MarketCandle],
    periodos: tuple[int, ...] = (9, 21, 200),
) -> dict[str, Decimal | None]:
    """
    Calcula EMAs para os períodos informados.
    Retorna dicionário ema_9, ema_21, ema_200.
    """
    df = candles_para_dataframe(candles)
    if df.is_empty() or len(df) < 2:
        return {f"ema_{p}": None for p in periodos}

    resultado: dict[str, Decimal | None] = {}
    for periodo in periodos:
        coluna = f"ema_{periodo}"
        if len(df) < periodo:
            resultado[coluna] = None
            continue
        serie = df.select(
            pl.col("fechamento").ewm_mean(span=periodo, adjust=False).alias(coluna)
        )
        valor = serie[coluna][-1]
        resultado[coluna] = ultimo_decimal(valor)
    return resultado
