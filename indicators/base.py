"""
Base para cálculo incremental de indicadores com Polars.
Evita recálculo completo da série a cada tick.
"""

from __future__ import annotations

from decimal import Decimal

import polars as pl

from storage.models import MarketCandle


def candles_para_dataframe(candles: list[MarketCandle]) -> pl.DataFrame:
    """Converte lista de candles para DataFrame Polars."""
    if not candles:
        return pl.DataFrame(
            schema={
                "fechamento": pl.Float64,
                "maxima": pl.Float64,
                "minima": pl.Float64,
                "volume": pl.Float64,
            }
        )
    return pl.DataFrame(
        {
            "fechamento": [float(c.fechamento) for c in candles],
            "maxima": [float(c.maxima) for c in candles],
            "minima": [float(c.minima) for c in candles],
            "volume": [float(c.volume) for c in candles],
            "abertura": [float(c.abertura) for c in candles],
        }
    )


def ultimo_decimal(valor: float | None) -> Decimal | None:
    """Converte último valor float para Decimal."""
    if valor is None:
        return None
    return Decimal(str(round(valor, 8)))
