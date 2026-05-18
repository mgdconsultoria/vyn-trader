"""
Repositório de trades, posições e sinais em SQLite.
"""

from __future__ import annotations

import json
from datetime import datetime
from decimal import Decimal

import aiosqlite

from storage.database import obter_conexao
from storage.models import Position, Sinal, Trade


class RepositorioTrades:
    """Persistência de operações simuladas e reais."""

    async def salvar_posicao(self, posicao: Position) -> None:
        """Insere ou atualiza posição."""
        db = await obter_conexao()
        try:
            await db.execute(
                """
                INSERT OR REPLACE INTO posicoes VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    posicao.id,
                    posicao.simbolo,
                    posicao.direcao,
                    str(posicao.tamanho),
                    str(posicao.preco_entrada),
                    str(posicao.stop_loss),
                    str(posicao.take_profit),
                    posicao.alavancagem,
                    posicao.aberta_em.isoformat(),
                    posicao.modo,
                    str(posicao.pnl_nao_realizado),
                    posicao.status,
                    posicao.fechada_em.isoformat() if posicao.fechada_em else None,
                    str(posicao.pnl_realizado) if posicao.pnl_realizado else None,
                ),
            )
            await db.commit()
        finally:
            await db.close()

    async def salvar_trade(self, trade: Trade) -> None:
        """Persiste trade executado."""
        db = await obter_conexao()
        try:
            await db.execute(
                """
                INSERT INTO trades VALUES (?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    trade.id,
                    trade.posicao_id,
                    trade.lado,
                    str(trade.preco),
                    str(trade.quantidade),
                    str(trade.taxa),
                    str(trade.slippage),
                    trade.executado_em.isoformat(),
                    trade.tipo,
                    str(trade.pnl_realizado) if trade.pnl_realizado else None,
                ),
            )
            await db.commit()
        finally:
            await db.close()

    async def salvar_sinal(self, sinal: Sinal) -> None:
        """Persiste sinal gerado."""
        db = await obter_conexao()
        try:
            await db.execute(
                """
                INSERT OR REPLACE INTO sinais VALUES (?,?,?,?,?,?,?,?,?,?)
                """,
                (
                    sinal.id,
                    sinal.criado_em.isoformat(),
                    sinal.direcao,
                    sinal.confianca,
                    str(sinal.entrada_sugerida) if sinal.entrada_sugerida else None,
                    str(sinal.stop_loss) if sinal.stop_loss else None,
                    str(sinal.take_profit) if sinal.take_profit else None,
                    sinal.risco_retorno,
                    json.dumps(sinal.motivo_detalhado, ensure_ascii=False),
                    json.dumps(sinal.indicadores_snapshot, ensure_ascii=False),
                ),
            )
            await db.commit()
        finally:
            await db.close()

    async def listar_posicoes_abertas(self) -> list[Position]:
        """Retorna posições com status ABERTA."""
        db = await obter_conexao()
        try:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM posicoes WHERE status = 'ABERTA'"
            )
            linhas = await cursor.fetchall()
        finally:
            await db.close()
        resultado = []
        for linha in linhas:
            resultado.append(
                Position(
                    id=linha["id"],
                    simbolo=linha["simbolo"],
                    direcao=linha["direcao"],
                    tamanho=Decimal(linha["tamanho"]),
                    preco_entrada=Decimal(linha["preco_entrada"]),
                    stop_loss=Decimal(linha["stop_loss"]),
                    take_profit=Decimal(linha["take_profit"]),
                    alavancagem=linha["alavancagem"],
                    aberta_em=datetime.fromisoformat(linha["aberta_em"]),
                    modo=linha["modo"],
                    pnl_nao_realizado=Decimal(linha["pnl_nao_realizado"] or "0"),
                    status=linha["status"],
                )
            )
        return resultado

    async def listar_trades_recentes(self, limite: int = 50) -> list[Trade]:
        """Lista trades mais recentes."""
        db = await obter_conexao()
        try:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute(
                "SELECT * FROM trades ORDER BY executado_em DESC LIMIT ?",
                (limite,),
            )
            linhas = await cursor.fetchall()
        finally:
            await db.close()
        return [
            Trade(
                id=l["id"],
                posicao_id=l["posicao_id"],
                lado=l["lado"],
                preco=Decimal(l["preco"]),
                quantidade=Decimal(l["quantidade"]),
                taxa=Decimal(l["taxa"] or "0"),
                slippage=Decimal(l["slippage"] or "0"),
                executado_em=datetime.fromisoformat(l["executado_em"]),
                tipo=l["tipo"],
                pnl_realizado=Decimal(l["pnl_realizado"]) if l["pnl_realizado"] else None,
            )
            for l in linhas
        ]

    async def salvar_estado(self, chave: str, valor: str) -> None:
        """Persiste estado da máquina de estados."""
        db = await obter_conexao()
        try:
            await db.execute(
                "INSERT OR REPLACE INTO estado_aplicacao VALUES (?, ?)",
                (chave, valor),
            )
            await db.commit()
        finally:
            await db.close()

    async def carregar_estado(self, chave: str) -> str | None:
        """Carrega estado persistido."""
        db = await obter_conexao()
        try:
            cursor = await db.execute(
                "SELECT valor FROM estado_aplicacao WHERE chave = ?",
                (chave,),
            )
            linha = await cursor.fetchone()
            return linha[0] if linha else None
        finally:
            await db.close()
