"""
Estratégia de confluência multi-timeframe.
15m define viés, 5m confirma, 1m dispara, 1s refina.
"""

from __future__ import annotations

from typing import Any

from config.settings import Configuracoes


def avaliar_confluencia(snapshot: dict, cfg: Configuracoes) -> dict[str, Any]:
    """
    Calcula scores por timeframe e confiança ponderada.
    Penaliza conflitos e mercado lateral no 15m.
    """
    tendencias = snapshot.get("tendencias", {})
    indicadores = snapshot.get("indicadores", {})

    score_15m = _score_timeframe_15m(tendencias.get("15m", {}), indicadores.get("15m", {}))
    score_5m = _score_timeframe_5m(tendencias.get("5m", {}), indicadores.get("5m", {}), tendencias.get("15m", {}))
    score_1m = _score_timeframe_1m(indicadores.get("1m", {}), tendencias.get("15m", {}))
    score_1s = _score_timeframe_1s(snapshot.get("spread_bps", 0), cfg)

    confianca = (
        cfg.peso_15m * score_15m
        + cfg.peso_5m * score_5m
        + cfg.peso_1m * score_1m
        + cfg.peso_1s * score_1s
    )

    vies_15m = tendencias.get("15m", {}).get("direcao", "LATERAL")
    penalidade_lateral = 25 if vies_15m == "LATERAL" else 0
    penalidade_conflito = _penalidade_conflito(tendencias)
    confianca = max(0, confianca - penalidade_lateral - penalidade_conflito)

    direcao = "NEUTRO"
    if vies_15m == "ALTA" and confianca >= 50:
        direcao = "LONG"
    elif vies_15m == "BAIXA" and confianca >= 50:
        direcao = "SHORT"

    fatores_pos, fatores_neg = _montar_fatores(tendencias, indicadores, vies_15m)

    return {
        "direcao": direcao,
        "confianca": round(confianca, 2),
        "motivo_detalhado": {
            "direcao": direcao,
            "confianca": round(confianca, 2),
            "fatores_positivos": fatores_pos,
            "fatores_negativos": fatores_neg,
            "timeframes_confirmados": _timeframes_confirmados(tendencias, vies_15m),
            "timeframes_pendentes": _timeframes_pendentes(tendencias, vies_15m),
            "cenario_rejeitado": _cenario_rejeitado(direcao, vies_15m),
            "scores": {"15m": score_15m, "5m": score_5m, "1m": score_1m, "1s": score_1s},
        },
    }


def _score_timeframe_15m(tendencia: dict, ind: dict) -> float:
    if tendencia.get("direcao") == "ALTA":
        return tendencia.get("forca", 50)
    if tendencia.get("direcao") == "BAIXA":
        return tendencia.get("forca", 50)
    return 25.0


def _score_timeframe_5m(tend_5m: dict, ind: dict, tend_15m: dict) -> float:
    base = tend_5m.get("forca", 30)
    if tend_5m.get("direcao") == tend_15m.get("direcao"):
        return min(100, base + 15)
    return max(0, base - 30)


def _score_timeframe_1m(ind: dict, tend_15m: dict) -> float:
    rsi = ind.get("rsi")
    vol = ind.get("volume_relativo")
    score = 40.0
    if rsi is not None:
        try:
            rsi_f = float(rsi)
            if tend_15m.get("direcao") == "ALTA" and 40 <= rsi_f <= 70:
                score += 30
            elif tend_15m.get("direcao") == "BAIXA" and 30 <= rsi_f <= 60:
                score += 30
        except (TypeError, ValueError):
            pass
    if vol and float(vol) >= 1.2:
        score += 20
    return min(100, score)


def _score_timeframe_1s(spread_bps: float, cfg: Configuracoes) -> float:
    if spread_bps <= cfg.spread_maximo_bps:
        return 80.0
    if spread_bps <= cfg.spread_maximo_bps * 1.5:
        return 50.0
    return 20.0


def _penalidade_conflito(tendencias: dict) -> float:
    direcoes = {t.get("direcao") for t in tendencias.values() if t}
    direcoes.discard("LATERAL")
    if len(direcoes) > 1:
        return 20.0
    return 0.0


def _montar_fatores(tendencias: dict, indicadores: dict, vies: str) -> tuple[list[str], list[str]]:
    pos, neg = [], []
    for tf, t in tendencias.items():
        if t.get("direcao") == vies:
            pos.append(f"{tf}: tendência {t.get('direcao')} força {t.get('forca')}")
        elif t.get("direcao") not in (vies, "LATERAL"):
            neg.append(f"{tf}: conflito com viés 15m")
    if vies == "LATERAL":
        neg.append("15m: mercado lateral sem direção clara")
    return pos, neg


def _timeframes_confirmados(tendencias: dict, vies: str) -> list[str]:
    return [tf for tf, t in tendencias.items() if t.get("direcao") == vies]


def _timeframes_pendentes(tendencias: dict, vies: str) -> list[str]:
    return [tf for tf, t in tendencias.items() if t.get("direcao") not in (vies, "LATERAL")]


def _cenario_rejeitado(direcao: str, vies: str) -> str:
    if direcao == "LONG":
        return "SHORT ignorado: viés 15m alta"
    if direcao == "SHORT":
        return "LONG ignorado: viés 15m baixa"
    return f"Sem confluência suficiente; viés 15m={vies}"
