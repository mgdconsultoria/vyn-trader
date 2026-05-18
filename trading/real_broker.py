"""
Broker de execução real na Binance Futures.
BLOQUEADO por padrão — exige ENABLE_REAL_TRADING e confirmações.
"""

from __future__ import annotations

import hashlib
import hmac
import time
from decimal import Decimal
from urllib.parse import urlencode

import httpx

from config.settings import obter_configuracoes
from storage.models import Position, Trade
from trading.paper_broker import ExecucaoRealDesabilitadaError


class CorretoraReal:
    """
    Envia ordens reais à Binance.
    Dupla verificação de segurança no construtor e em cada ordem.
    """

    def __init__(self) -> None:
        self._cfg = obter_configuracoes()
        if not self._cfg.trading_real_permitido():
            raise ExecucaoRealDesabilitadaError(
                "Trading real desabilitado. Configure ENABLE_REAL_TRADING=true "
                "e CONFIRMACAO_REAL_TRADING=true com API keys válidas."
            )
        self._cliente = httpx.AsyncClient(
            base_url=self._cfg.url_rest_binance(),
            timeout=30.0,
        )

    def _assinar(self, params: dict) -> dict:
        """Assina requisição com API secret."""
        params["timestamp"] = int(time.time() * 1000)
        query = urlencode(params)
        assinatura = hmac.new(
            self._cfg.binance_api_secret.encode(),
            query.encode(),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = assinatura
        return params

    async def abrir_posicao(self, posicao: Position, preco_mercado: Decimal) -> Trade:
        """Envia ordem market real — apenas com gates satisfeitos."""
        if not self._cfg.trading_real_permitido():
            raise ExecucaoRealDesabilitadaError("Trading real não autorizado")

        params = self._assinar({
            "symbol": self._cfg.simbolo,
            "side": "BUY" if posicao.direcao == "LONG" else "SELL",
            "type": "MARKET",
            "quantity": str(posicao.tamanho),
        })
        headers = {"X-MBX-APIKEY": self._cfg.binance_api_key}
        resposta = await self._cliente.post(
            "/fapi/v1/order",
            params=params,
            headers=headers,
        )
        resposta.raise_for_status()
        dados = resposta.json()
        return Trade(
            posicao_id=posicao.id,
            lado="COMPRA" if posicao.direcao == "LONG" else "VENDA",
            preco=Decimal(dados.get("avgPrice", str(preco_mercado))),
            quantidade=posicao.tamanho,
            tipo="ENTRADA",
        )

    async def fechar_posicao(
        self,
        posicao: Position,
        preco_mercado: Decimal,
        tipo: str = "SAIDA",
    ) -> Trade:
        """Fecha posição real."""
        if not self._cfg.trading_real_permitido():
            raise ExecucaoRealDesabilitadaError("Trading real não autorizado")
        lado = "SELL" if posicao.direcao == "LONG" else "BUY"
        params = self._assinar({
            "symbol": self._cfg.simbolo,
            "side": lado,
            "type": "MARKET",
            "quantity": str(posicao.tamanho),
            "reduceOnly": "true",
        })
        headers = {"X-MBX-APIKEY": self._cfg.binance_api_key}
        resposta = await self._cliente.post(
            "/fapi/v1/order",
            params=params,
            headers=headers,
        )
        resposta.raise_for_status()
        return Trade(
            posicao_id=posicao.id,
            lado="VENDA" if posicao.direcao == "LONG" else "COMPRA",
            preco=preco_mercado,
            quantidade=posicao.tamanho,
            tipo=tipo,
        )
