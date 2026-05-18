"""
Tipos de eventos internos do Vyn Trader.
Comunicação desacoplada entre módulos.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any
from uuid import uuid4


class TipoEvento(str, Enum):
    """Catálogo de eventos do sistema."""

    NOVO_CANDLE = "novo_candle"
    TENDENCIA_ALTERADA = "tendencia_alterada"
    SINAL_DETECTADO = "sinal_detectado"
    ENTRADA_APROVADA = "entrada_aprovada"
    ENTRADA_REJEITADA = "entrada_rejeitada"
    POSICAO_ABERTA = "posicao_aberta"
    POSICAO_FECHADA = "posicao_fechada"
    STOP_ATINGIDO = "stop_atingido"
    TAKE_ATINGIDO = "take_atingido"
    LIMITE_RISCO_ATINGIDO = "limite_risco_atingido"
    WEBSOCKET_DESCONECTADO = "websocket_desconectado"
    WEBSOCKET_RECONECTADO = "websocket_reconectado"
    LLM_RESPOSTA_VALIDA = "llm_resposta_valida"
    LLM_RESPOSTA_INVALIDA = "llm_resposta_invalida"
    ESTADO_ALTERADO = "estado_alterado"
    ALERTA_RISCO = "alerta_risco"
    HEARTBEAT = "heartbeat"
    DADOS_ATRASADOS = "dados_atrasados"
    COMPONENTE_CRITICO_FALHOU = "componente_critico_falhou"
    CONEXAO_BINANCE_ESTABELECIDA = "conexao_binance_estabelecida"
    CONEXAO_BINANCE_FALHOU = "conexao_binance_falhou"
    ATUALIZACAO_UI = "atualizacao_ui"


@dataclass
class EventoBase:
    """Evento base publicado no barramento."""

    tipo: TipoEvento
    modulo_origem: str
    payload: dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.utcnow)
    correlacao_id: str = field(default_factory=lambda: str(uuid4()))
