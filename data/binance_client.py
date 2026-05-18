"""
Cliente REST assíncrono para Binance USD-M Futures.
Usado para backfill inicial e validação de conectividade.
"""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

import httpx

from config.settings import obter_configuracoes
from storage.models import MarketCandle
from util.logs import obter_logger

logger = obter_logger("data.binance_client")

MAPEAMENTO_INTERVALO = {
    "1s": "1s",
    "1m": "1m",
    "5m": "5m",
    "15m": "15m",
}


class ClienteBinance:
    """Cliente HTTP para endpoints públicos de klines."""

    def __init__(self) -> None:
        self._cfg = obter_configuracoes()
        self._cliente = httpx.AsyncClient(
            base_url=self._cfg.url_rest_binance(),
            timeout=30.0,
        )

    async def fechar(self) -> None:
        """Encerra cliente HTTP."""
        await self._cliente.aclose()

    async def testar_conexao(self) -> bool:
        """Ping na API Futures."""
        try:
            resposta = await self._cliente.get("/fapi/v1/ping")
            return resposta.status_code == 200
        except httpx.HTTPError as erro:
            logger.error("Falha conexão Binance: %s", erro)
            return False

    async def obter_preco_atual(self) -> Decimal:
        """Último preço do símbolo."""
        resposta = await self._cliente.get(
            "/fapi/v1/ticker/price",
            params={"symbol": self._cfg.simbolo},
        )
        resposta.raise_for_status()
        return Decimal(resposta.json()["price"])

    async def obter_klines(
        self,
        timeframe: str,
        limite: int = 500,
        inicio_ms: int | None = None,
    ) -> list[MarketCandle]:
        """
        Busca candles históricos via REST.
        Usado no boot para popular janela de 6 horas.
        """
        intervalo = MAPEAMENTO_INTERVALO.get(timeframe, timeframe)
        params: dict[str, Any] = {
            "symbol": self._cfg.simbolo,
            "interval": intervalo,
            "limit": min(limite, 1500),
        }
        if inicio_ms:
            params["startTime"] = inicio_ms

        try:
            resposta = await self._cliente.get("/fapi/v1/klines", params=params)
            resposta.raise_for_status()
        except httpx.HTTPError:
            if timeframe == "1s":
                return await self._obter_klines_1s_agregado(limite)
            raise

        candles = []
        for k in resposta.json():
            candles.append(self._parsear_kline(k, timeframe))
        return candles

    async def _obter_klines_1s_agregado(self, limite: int) -> list[MarketCandle]:
        """Fallback: agrega 1m em pseudo-1s quando API 1s indisponível."""
        klines_1m = await self.obter_klines("1m", limite=min(limite // 60 + 1, 500))
        if not klines_1m:
            return []
        ultimo = klines_1m[-1]
        return [
            MarketCandle(
                simbolo=ultimo.simbolo,
                timeframe="1s",
                abertura_ts=ultimo.fechamento_ts,
                fechamento_ts=ultimo.fechamento_ts,
                abertura=ultimo.fechamento,
                maxima=ultimo.maxima,
                minima=ultimo.minima,
                fechamento=ultimo.fechamento,
                volume=ultimo.volume / Decimal("60"),
                fechado=True,
                fonte="agregado",
            )
        ]

    def _parsear_kline(self, dados: list, timeframe: str) -> MarketCandle:
        """Converte array kline Binance para MarketCandle."""
        abertura_ts = datetime.fromtimestamp(dados[0] / 1000, tz=timezone.utc)
        fechamento_ts = datetime.fromtimestamp(dados[6] / 1000, tz=timezone.utc)
        return MarketCandle(
            simbolo=self._cfg.simbolo,
            timeframe=timeframe,
            abertura_ts=abertura_ts,
            fechamento_ts=fechamento_ts,
            abertura=Decimal(dados[1]),
            maxima=Decimal(dados[2]),
            minima=Decimal(dados[3]),
            fechamento=Decimal(dados[4]),
            volume=Decimal(dados[5]),
            volume_quote=Decimal(dados[7]) if len(dados) > 7 else None,
            fechado=True,
            fonte="rest",
        )
