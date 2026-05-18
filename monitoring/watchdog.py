"""
Watchdog de processos — detecta congelamento e dados atrasados.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from config.settings import obter_configuracoes
from data.market_data_service import ServicoDadosMercado
from events.event_bus import BarramentoEventos
from events.event_types import EventoBase, TipoEvento
from util.logs import obter_logger

logger = obter_logger("monitoring.watchdog")


class Watchdog:
    """Loop periódico de verificação de saúde."""

    def __init__(
        self,
        servico_dados: ServicoDadosMercado,
        barramento: BarramentoEventos,
        obter_estado,
    ) -> None:
        self._cfg = obter_configuracoes()
        self._servico = servico_dados
        self._barramento = barramento
        self._obter_estado = obter_estado
        self._executando = False
        self._tarefa: asyncio.Task | None = None

    async def iniciar(self) -> None:
        self._executando = True
        self._tarefa = asyncio.create_task(self._loop())

    async def parar(self) -> None:
        self._executando = False
        if self._tarefa:
            self._tarefa.cancel()

    async def _loop(self) -> None:
        while self._executando:
            await asyncio.sleep(self._cfg.watchdog_intervalo_seg)
            if self._servico.dados_atrasados():
                await self._barramento.publicar(
                    EventoBase(
                        tipo=TipoEvento.DADOS_ATRASADOS,
                        modulo_origem="watchdog",
                    )
                )
                logger.warning("Dados de mercado atrasados detectados")
            await self._barramento.publicar(
                EventoBase(
                    tipo=TipoEvento.HEARTBEAT,
                    modulo_origem="watchdog",
                    payload={"estado": self._obter_estado()},
                )
            )
