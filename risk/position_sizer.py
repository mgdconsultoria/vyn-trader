"""
Dimensionamento de posição baseado em risco percentual do equity.
"""

from __future__ import annotations

from config.settings import Configuracoes


def calcular_tamanho_posicao(
    equity: float,
    entrada: float,
    stop: float,
    cfg: Configuracoes,
) -> float:
    """
    Calcula quantidade em USDT arriscando RISCO_MAX_POR_TRADE_PCT do equity.
    Limita ao tamanho máximo por posição.
    """
    risco_usdt = equity * (cfg.risco_max_por_trade_pct / 100)
    distancia_stop = abs(entrada - stop)
    if distancia_stop <= 0 or entrada <= 0:
        return 0.0

    quantidade = risco_usdt / distancia_stop
    max_qtd = cfg.tamanho_max_posicao_usdt / entrada
    return min(quantidade, max_qtd)
