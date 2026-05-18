"""Fixtures pytest."""

import pytest
from decimal import Decimal
from datetime import datetime, timezone

from storage.models import MarketCandle, Sinal


@pytest.fixture
def candle_long():
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    candles = []
    preco = 60000.0
    for i in range(250):
        preco += 10
        candles.append(
            MarketCandle(
                simbolo="BTCUSDT",
                timeframe="15m",
                abertura_ts=base,
                fechamento_ts=base,
                abertura=Decimal(str(preco - 5)),
                maxima=Decimal(str(preco + 20)),
                minima=Decimal(str(preco - 20)),
                fechamento=Decimal(str(preco)),
                volume=Decimal("100"),
                fechado=True,
            )
        )
    return candles


@pytest.fixture
def sinal_long_valido():
    return Sinal(
        direcao="LONG",
        confianca=72,
        entrada_sugerida=Decimal("61000"),
        stop_loss=Decimal("60500"),
        take_profit=Decimal("62000"),
        risco_retorno=2.0,
        motivo_detalhado={"scores": {}},
    )
