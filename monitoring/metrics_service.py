"""
Coleta métricas internas para dashboard.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field


@dataclass
class ServicoMetricas:
    """Métricas em memória do sistema."""

    inicio: float = field(default_factory=time.time)
    candles_processados: int = 0
    sinais_gerados: int = 0
    sinais_rejeitados: int = 0
    trades_fechados: int = 0
    wins: int = 0
    latencia_ws_ms: float = 0.0
    tempo_inferencia_llm_ms: float = 0.0
    llm_respostas_invalidas: int = 0
    erros_por_modulo: dict = field(default_factory=dict)

    def registrar_candle(self) -> None:
        self.candles_processados += 1

    def registrar_sinal(self, rejeitado: bool = False) -> None:
        self.sinais_gerados += 1
        if rejeitado:
            self.sinais_rejeitados += 1

    def registrar_trade_fechado(self, pnl: float) -> None:
        self.trades_fechados += 1
        if pnl > 0:
            self.wins += 1

    def registrar_erro(self, modulo: str) -> None:
        self.erros_por_modulo[modulo] = self.erros_por_modulo.get(modulo, 0) + 1

    def snapshot(self) -> dict:
        uptime = time.time() - self.inicio
        winrate = (self.wins / self.trades_fechados * 100) if self.trades_fechados else 0
        return {
            "uptime_segundos": int(uptime),
            "candles_processados": self.candles_processados,
            "sinais_gerados": self.sinais_gerados,
            "sinais_rejeitados": self.sinais_rejeitados,
            "trades_fechados": self.trades_fechados,
            "winrate_pct": round(winrate, 2),
            "latencia_ws_ms": self.latencia_ws_ms,
            "tempo_inferencia_llm_ms": self.tempo_inferencia_llm_ms,
            "llm_respostas_invalidas": self.llm_respostas_invalidas,
            "erros_por_modulo": self.erros_por_modulo,
        }
