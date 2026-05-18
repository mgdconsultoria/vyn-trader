"""
Barramento de eventos assíncrono pub/sub in-process.
Reduz acoplamento entre dados, estratégia, risco e UI.
"""

from __future__ import annotations

import asyncio
from collections import defaultdict
from typing import Awaitable, Callable

from events.event_types import EventoBase, TipoEvento

OuvinteEvento = Callable[[EventoBase], Awaitable[None]]


class BarramentoEventos:
    """Pub/sub assíncrono com fila interna."""

    def __init__(self) -> None:
        self._ouvintes: dict[TipoEvento, list[OuvinteEvento]] = defaultdict(list)
        self._ouvintes_globais: list[OuvinteEvento] = []
        self._fila: asyncio.Queue[EventoBase] = asyncio.Queue(maxsize=10000)
        self._tarefa_processamento: asyncio.Task | None = None

    def inscrever(self, tipo: TipoEvento, ouvinte: OuvinteEvento) -> None:
        """Registra ouvinte para tipo específico."""
        self._ouvintes[tipo].append(ouvinte)

    def inscrever_global(self, ouvinte: OuvinteEvento) -> None:
        """Registra ouvinte para todos os eventos."""
        self._ouvintes_globais.append(ouvinte)

    async def publicar(self, evento: EventoBase) -> None:
        """Enfileira evento para processamento."""
        await self._fila.put(evento)

    async def iniciar(self) -> None:
        """Inicia loop de processamento da fila."""
        if self._tarefa_processamento is None:
            self._tarefa_processamento = asyncio.create_task(self._processar_fila())

    async def parar(self) -> None:
        """Cancela processamento."""
        if self._tarefa_processamento:
            self._tarefa_processamento.cancel()
            try:
                await self._tarefa_processamento
            except asyncio.CancelledError:
                pass
            self._tarefa_processamento = None

    async def _processar_fila(self) -> None:
        """Consome fila e notifica ouvintes."""
        while True:
            evento = await self._fila.get()
            for ouvinte in self._ouvintes_globais:
                await ouvinte(evento)
            for ouvinte in self._ouvintes.get(evento.tipo, []):
                await ouvinte(evento)
            self._fila.task_done()
