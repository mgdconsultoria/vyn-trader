"""
Gerenciador WebSocket Binance Futures.
Reconexão automática, heartbeat e streams de kline.
"""

from __future__ import annotations

import asyncio
import json
from datetime import datetime, timezone
from decimal import Decimal

import websockets

from config.settings import obter_configuracoes
from data.binance_client import MAPEAMENTO_INTERVALO
from events.event_bus import BarramentoEventos
from events.event_types import EventoBase, TipoEvento
from storage.models import MarketCandle
from util.logs import obter_logger, registrar_evento

logger = obter_logger("data.websocket_manager")


class GerenciadorWebSocket:
    """
    Mantém conexão WS com streams de kline e book ticker.
    Emite novo_candle e eventos de conectividade.
    """

    def __init__(
        self,
        barramento: BarramentoEventos,
        callback_candle,
    ) -> None:
        self._cfg = obter_configuracoes()
        self._barramento = barramento
        self._callback_candle = callback_candle
        self._executando = False
        self._tarefa: asyncio.Task | None = None
        self._desconexoes = 0
        self._ultimo_evento = datetime.now(timezone.utc)

    async def iniciar(self) -> None:
        """Inicia loop de conexão."""
        self._executando = True
        self._tarefa = asyncio.create_task(self._loop_conexao())

    async def parar(self) -> None:
        """Para conexão."""
        self._executando = False
        if self._tarefa:
            self._tarefa.cancel()
            try:
                await self._tarefa
            except asyncio.CancelledError:
                pass

    async def _loop_conexao(self) -> None:
        """Loop com backoff exponencial."""
        tentativa = 0
        simbolo = self._cfg.simbolo.lower()
        streams = [
            f"{simbolo}@kline_{MAPEAMENTO_INTERVALO.get(tf, tf)}"
            for tf in self._cfg.lista_timeframes()
            if tf != "1s" or True
        ]
        streams.append(f"{simbolo}@bookTicker")
        url = f"{self._cfg.url_ws_binance()}/stream?streams={'/'.join(streams)}"

        while self._executando:
            try:
                async with websockets.connect(url, ping_interval=20) as ws:
                    tentativa = 0
                    await self._barramento.publicar(
                        EventoBase(
                            tipo=TipoEvento.WEBSOCKET_RECONECTADO,
                            modulo_origem="websocket_manager",
                        )
                    )
                    registrar_evento(
                        "data.websocket_manager",
                        "websocket_reconectado",
                        motivo="Conexão estabelecida",
                    )
                    async for mensagem in ws:
                        self._ultimo_evento = datetime.now(timezone.utc)
                        await self._processar_mensagem(json.loads(mensagem))
            except Exception as erro:
                self._desconexoes += 1
                logger.warning("WebSocket desconectado: %s", erro)
                await self._barramento.publicar(
                    EventoBase(
                        tipo=TipoEvento.WEBSOCKET_DESCONECTADO,
                        modulo_origem="websocket_manager",
                        payload={"erro": str(erro), "desconexoes": self._desconexoes},
                    )
                )
                tentativa += 1
                await asyncio.sleep(min(60, 2**tentativa))

    async def _processar_mensagem(self, dados: dict) -> None:
        """Processa mensagem multiplexada."""
        payload = dados.get("data", dados)
        if "k" in payload:
            await self._processar_kline(payload["k"])
        elif "b" in payload and "a" in payload:
            bid = Decimal(payload["b"])
            ask = Decimal(payload["a"])
            spread = float((ask - bid) / bid * 10000) if bid > 0 else 0
            await self._callback_candle(
                None,
                preco=(bid + ask) / 2,
                spread_bps=spread,
            )

    async def _processar_kline(self, k: dict) -> None:
        """Normaliza kline WS para MarketCandle."""
        intervalo_para_tf = {v: chave for chave, v in MAPEAMENTO_INTERVALO.items()}
        intervalo = k["i"]
        timeframe = intervalo_para_tf.get(intervalo, intervalo)

        candle = MarketCandle(
            simbolo=self._cfg.simbolo,
            timeframe=timeframe,
            abertura_ts=datetime.fromtimestamp(k["t"] / 1000, tz=timezone.utc),
            fechamento_ts=datetime.fromtimestamp(k["T"] / 1000, tz=timezone.utc),
            abertura=Decimal(k["o"]),
            maxima=Decimal(k["h"]),
            minima=Decimal(k["l"]),
            fechamento=Decimal(k["c"]),
            volume=Decimal(k["v"]),
            fechado=bool(k["x"]),
            fonte="websocket",
        )
        await self._callback_candle(candle)

    def instavel(self) -> bool:
        """True se muitas desconexões recentes."""
        return self._desconexoes >= 3
