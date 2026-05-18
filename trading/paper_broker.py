"""
Broker de paper trading com slippage, taxa, spread e delay.
Simula execução realista sem enviar ordens à exchange.
"""

from __future__ import annotations

import asyncio
from decimal import Decimal

from config.settings import obter_configuracoes
from storage.models import Position, Trade
from util.logs import registrar_evento


class ExecucaoRealDesabilitadaError(Exception):
    """Erro ao tentar trading real sem autorização."""


class CorretoraPaper:
    """
    Simula abertura e fechamento de posições.
    Aplica custos para PnL líquido realista.
    """

    def __init__(self) -> None:
        self._cfg = obter_configuracoes()

    async def abrir_posicao(
        self,
        posicao: Position,
        preco_mercado: Decimal,
    ) -> Trade:
        """Simula entrada com slippage e taxa taker."""
        await asyncio.sleep(self._cfg.paper_delay_ms / 1000)
        preco_exec = self._aplicar_slippage(preco_mercado, posicao.direcao, entrada=True)
        taxa = preco_exec * posicao.tamanho * Decimal(str(self._cfg.paper_taxa_taker))
        slippage_val = abs(preco_exec - preco_mercado) * posicao.tamanho

        trade = Trade(
            posicao_id=posicao.id,
            lado="COMPRA" if posicao.direcao == "LONG" else "VENDA",
            preco=preco_exec,
            quantidade=posicao.tamanho,
            taxa=taxa,
            slippage=slippage_val,
            tipo="ENTRADA",
        )
        registrar_evento(
            "trading.paper_broker",
            "posicao_aberta",
            decisao=posicao.direcao,
            motivo="Paper trade executado",
            contexto={"preco": str(preco_exec), "taxa": str(taxa)},
        )
        return trade

    async def fechar_posicao(
        self,
        posicao: Position,
        preco_mercado: Decimal,
        tipo: str = "SAIDA",
    ) -> Trade:
        """Simula saída e calcula PnL líquido."""
        await asyncio.sleep(self._cfg.paper_delay_ms / 1000)
        preco_exec = self._aplicar_slippage(preco_mercado, posicao.direcao, entrada=False)
        taxa = preco_exec * posicao.tamanho * Decimal(str(self._cfg.paper_taxa_taker))

        if posicao.direcao == "LONG":
            pnl_bruto = (preco_exec - posicao.preco_entrada) * posicao.tamanho
        else:
            pnl_bruto = (posicao.preco_entrada - preco_exec) * posicao.tamanho

        pnl_liquido = pnl_bruto - taxa

        trade = Trade(
            posicao_id=posicao.id,
            lado="VENDA" if posicao.direcao == "LONG" else "COMPRA",
            preco=preco_exec,
            quantidade=posicao.tamanho,
            taxa=taxa,
            slippage=abs(preco_exec - preco_mercado) * posicao.tamanho,
            tipo=tipo,
            pnl_realizado=pnl_liquido,
        )
        return trade

    def _aplicar_slippage(
        self,
        preco: Decimal,
        direcao: str,
        entrada: bool,
    ) -> Decimal:
        """Aplica slippage em bps desfavorável ao trader."""
        bps = Decimal(str(self._cfg.paper_slippage_bps / 10000))
        spread = Decimal(str(self._cfg.spread_maximo_bps / 10000 / 2))
        fator = bps + spread
        if (direcao == "LONG" and entrada) or (direcao == "SHORT" and not entrada):
            return preco * (1 + fator)
        return preco * (1 - fator)
