"""
Modelos de dados Pydantic do Vyn Trader.
Representam candles, sinais, posições, trades e eventos de sistema.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field


def gerar_id() -> str:
    """Gera identificador único."""
    return str(uuid4())


class MarketCandle(BaseModel):
    """Candle de mercado normalizado."""

    simbolo: str
    timeframe: str
    abertura_ts: datetime
    fechamento_ts: datetime
    abertura: Decimal
    maxima: Decimal
    minima: Decimal
    fechamento: Decimal
    volume: Decimal
    volume_quote: Decimal | None = None
    fechado: bool = True
    fonte: Literal["websocket", "rest", "agregado"] = "websocket"


class Sinal(BaseModel):
    """Sinal de trading com explicação completa."""

    id: str = Field(default_factory=gerar_id)
    criado_em: datetime = Field(default_factory=datetime.utcnow)
    direcao: Literal["LONG", "SHORT", "NEUTRO"]
    confianca: float
    entrada_sugerida: Decimal | None = None
    stop_loss: Decimal | None = None
    take_profit: Decimal | None = None
    risco_retorno: float | None = None
    motivo_detalhado: dict[str, Any] = Field(default_factory=dict)
    indicadores_snapshot: dict[str, Any] = Field(default_factory=dict)
    expirado_em: datetime | None = None


class Position(BaseModel):
    """Posição aberta ou fechada."""

    id: str = Field(default_factory=gerar_id)
    simbolo: str
    direcao: Literal["LONG", "SHORT"]
    tamanho: Decimal
    preco_entrada: Decimal
    stop_loss: Decimal
    take_profit: Decimal
    alavancagem: int = 1
    aberta_em: datetime = Field(default_factory=datetime.utcnow)
    modo: Literal["PAPER", "REAL"] = "PAPER"
    pnl_nao_realizado: Decimal = Decimal("0")
    status: Literal["ABERTA", "FECHANDO", "FECHADA"] = "ABERTA"
    fechada_em: datetime | None = None
    pnl_realizado: Decimal | None = None


class Trade(BaseModel):
    """Execução individual (entrada/saída)."""

    id: str = Field(default_factory=gerar_id)
    posicao_id: str
    lado: Literal["COMPRA", "VENDA"]
    preco: Decimal
    quantidade: Decimal
    taxa: Decimal = Decimal("0")
    slippage: Decimal = Decimal("0")
    executado_em: datetime = Field(default_factory=datetime.utcnow)
    tipo: Literal["ENTRADA", "SAIDA", "STOP", "TAKE", "MANUAL", "TEMPO"]
    pnl_realizado: Decimal | None = None


class RiskEvent(BaseModel):
    """Evento de risco registrado."""

    id: str = Field(default_factory=gerar_id)
    criado_em: datetime = Field(default_factory=datetime.utcnow)
    tipo: str
    severidade: Literal["INFO", "WARNING", "CRITICAL"]
    mensagem: str
    contexto: dict[str, Any] = Field(default_factory=dict)
    bloqueio_ativo: bool = False


class LLMDecision(BaseModel):
    """Decisão validada do auditor LLM."""

    id: str = Field(default_factory=gerar_id)
    criado_em: datetime = Field(default_factory=datetime.utcnow)
    modelo: str
    prompt_versao: str
    entrada_contexto_hash: str
    parecer: Literal["CONCORDA", "DISCORDA", "NEUTRO", "INCONCLUSIVO"]
    confianca_ajustada: float | None = None
    explicacao: str
    inconsistencias: list[str] = Field(default_factory=list)
    tempo_inferencia_ms: int = 0
    valido: bool = True


class LLMRespostaSchema(BaseModel):
    """Schema JSON esperado do Ollama."""

    parecer: Literal["CONCORDA", "DISCORDA", "NEUTRO", "INCONCLUSIVO"]
    confianca_ajustada: float | None = None
    explicacao: str
    inconsistencias: list[str] = Field(default_factory=list)
    fatores_contextuais: list[str] = Field(default_factory=list)


class SystemEvent(BaseModel):
    """Evento genérico de sistema."""

    id: str = Field(default_factory=gerar_id)
    criado_em: datetime = Field(default_factory=datetime.utcnow)
    tipo: str
    modulo: str
    nivel: str
    mensagem: str
    payload: dict[str, Any] = Field(default_factory=dict)
