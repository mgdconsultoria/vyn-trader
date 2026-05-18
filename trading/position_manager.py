"""
Gerenciador de posições abertas e PnL não realizado.
"""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal

from storage.models import Position
from storage.trade_repository import RepositorioTrades
from strategy.exit_rules import avaliar_saida


class GerenciadorPosicoes:
    """Mantém posições em memória sincronizadas com SQLite."""

    def __init__(self, repositorio: RepositorioTrades) -> None:
        self._repo = repositorio
        self._posicoes: dict[str, Position] = {}

    async def carregar(self) -> None:
        """Restaura posições abertas após crash."""
        for p in await self._repo.listar_posicoes_abertas():
            self._posicoes[p.id] = p

    def listar_abertas(self) -> list[Position]:
        return [p for p in self._posicoes.values() if p.status == "ABERTA"]

    async def adicionar(self, posicao: Position) -> None:
        self._posicoes[posicao.id] = posicao
        await self._repo.salvar_posicao(posicao)

    async def atualizar_pnl(self, preco: Decimal) -> None:
        """Recalcula PnL não realizado de todas posições."""
        for p in self.listar_abertas():
            if p.direcao == "LONG":
                p.pnl_nao_realizado = (preco - p.preco_entrada) * p.tamanho
            else:
                p.pnl_nao_realizado = (p.preco_entrada - preco) * p.tamanho
            await self._repo.salvar_posicao(p)

    async def fechar(self, posicao_id: str, pnl: Decimal) -> Position | None:
        """Marca posição como fechada."""
        p = self._posicoes.get(posicao_id)
        if not p:
            return None
        p.status = "FECHADA"
        p.fechada_em = datetime.now(timezone.utc)
        p.pnl_realizado = pnl
        await self._repo.salvar_posicao(p)
        return p

    async def verificar_saidas(self, preco: Decimal) -> list[tuple[Position, str, str]]:
        """Retorna lista de (posição, ação, motivo) para fechar."""
        saidas = []
        for p in self.listar_abertas():
            acao, motivo = avaliar_saida(p, preco)
            if acao != "MANTER":
                saidas.append((p, acao, motivo))
        return saidas
