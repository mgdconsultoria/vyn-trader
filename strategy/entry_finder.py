"""
Localizador de níveis de entrada, stop e take profit.
Stop obrigatório baseado em ATR ou swing no 5m.
"""

from __future__ import annotations

from decimal import Decimal

from config.settings import Configuracoes
from data.market_data_service import ServicoDadosMercado


def encontrar_niveis_entrada(
    servico: ServicoDadosMercado,
    direcao: str,
    cfg: Configuracoes,
) -> dict:
    """
    Define entrada no fechamento atual, stop via ATR 5m e take por RR mínimo.
    Nunca retorna trade sem stop e take — requisito de segurança.
    """
    preco = servico.preco_atual
    ind_5m = servico.calcular_indicadores_timeframe("5m")
    atr = ind_5m.get("atr")

    if not preco or preco <= 0:
        return {}

    atr_val = float(atr) if atr else float(preco) * 0.002
    distancia_stop = Decimal(str(atr_val * cfg.k_atr_stop))

    if direcao == "LONG":
        entrada = preco
        stop = entrada - distancia_stop
        risco = entrada - stop
        take = entrada + Decimal(str(float(risco) * cfg.rr_minimo))
    else:
        entrada = preco
        stop = entrada + distancia_stop
        risco = stop - entrada
        take = entrada - Decimal(str(float(risco) * cfg.rr_minimo))

    if risco <= 0:
        return {}

    if direcao == "LONG":
        rr = float((take - entrada) / risco)
    else:
        rr = float((entrada - take) / risco)

    return {
        "entrada": entrada,
        "stop": stop,
        "take": take,
        "risco_retorno": round(rr, 2),
    }
