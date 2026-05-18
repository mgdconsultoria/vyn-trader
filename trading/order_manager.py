"""
Orquestrador de ordens — delega para paper ou real broker.
Garante que ordens reais nunca passem sem validação.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Union

from config.settings import obter_configuracoes
from storage.models import Position, Trade
from trading.paper_broker import CorretoraPaper
from trading.real_broker import CorretoraReal, ExecucaoRealDesabilitadaError


class GerenciadorOrdens:
    """Interface única de execução para o motor."""

    def __init__(self) -> None:
        self._cfg = obter_configuracoes()
        self._paper = CorretoraPaper()
        self._real: CorretoraReal | None = None
        if self._cfg.trading_real_permitido():
            try:
                self._real = CorretoraReal()
            except ExecucaoRealDesabilitadaError:
                self._real = None

    @property
    def modo(self) -> str:
        return "REAL" if self._cfg.trading_real_permitido() and self._real else "PAPER"

    async def executar_entrada(
        self,
        posicao: Position,
        preco: Decimal,
    ) -> Trade:
        """Abre posição no broker ativo."""
        if self.modo == "REAL" and self._real:
            return await self._real.abrir_posicao(posicao, preco)
        posicao.modo = "PAPER"
        return await self._paper.abrir_posicao(posicao, preco)

    async def executar_saida(
        self,
        posicao: Position,
        preco: Decimal,
        tipo: str = "SAIDA",
    ) -> Trade:
        """Fecha posição."""
        if self.modo == "REAL" and self._real:
            return await self._real.fechar_posicao(posicao, preco, tipo)
        return await self._paper.fechar_posicao(posicao, preco, tipo)
