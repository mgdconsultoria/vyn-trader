"""Testes de indicadores."""

from decimal import Decimal
from datetime import datetime, timezone

from indicators.ema import calcular_emas
from indicators.rsi import calcular_rsi
from storage.models import MarketCandle


def test_ema_calcula(candle_long):
    emas = calcular_emas(candle_long)
    assert emas["ema_9"] is not None
    assert emas["ema_21"] is not None


def test_rsi_range(candle_long):
    rsi = calcular_rsi(candle_long)
    assert rsi is not None
    assert 0 <= float(rsi) <= 100
