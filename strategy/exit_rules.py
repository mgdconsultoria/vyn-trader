"""
Regras de saída: stop, take, trailing, break-even e tempo máximo.
Monitora posições abertas a cada atualização de preço.
"""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal
from typing import Literal

from config.settings import obter_configuracoes
from storage.models import Position


def avaliar_saida(
    posicao: Position,
    preco_atual: Decimal,
) -> tuple[Literal["MANTER", "STOP", "TAKE", "TEMPO"] | str, str]:
    """
    Verifica se posição deve ser fechada.
    Retorna ação e motivo em português.
    """
    cfg = obter_configuracoes()
    agora = datetime.now(timezone.utc)
    duracao_min = (agora - posicao.aberta_em).total_seconds() / 60

    if duracao_min >= cfg.duracao_max_trade_min:
        return "TEMPO", f"Duração máxima {cfg.duracao_max_trade_min} min atingida"

    if posicao.direcao == "LONG":
        if preco_atual <= posicao.stop_loss:
            return "STOP", "Stop loss atingido"
        if preco_atual >= posicao.take_profit:
            return "TAKE", "Take profit atingido"
    else:
        if preco_atual >= posicao.stop_loss:
            return "STOP", "Stop loss atingido"
        if preco_atual <= posicao.take_profit:
            return "TAKE", "Take profit atingido"

    return "MANTER", "Posição dentro dos parâmetros"
