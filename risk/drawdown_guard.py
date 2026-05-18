"""
Guarda de drawdown diário.
Bloqueia novas entradas quando perda diária excede limite.
"""

from __future__ import annotations

from datetime import date

from config.settings import obter_configuracoes


class GuardaDrawdown:
    """Monitora PnL acumulado do dia."""

    def __init__(self) -> None:
        self._cfg = obter_configuracoes()
        self._pnl_dia: float = 0.0
        self._dia: date = date.today()
        self._pico_equity: float | None = None

    def registrar_pnl(self, pnl: float) -> None:
        """Acumula PnL realizado do dia."""
        hoje = date.today()
        if hoje != self._dia:
            self._pnl_dia = 0.0
            self._dia = hoje
        self._pnl_dia += pnl

    def atingiu_limite(self, equity: float) -> bool:
        """True se perda percentual ou absoluta excedeu limites."""
        if equity <= 0:
            return True
        perda_pct = abs(min(0, self._pnl_dia)) / equity * 100
        perda_abs = abs(min(0, self._pnl_dia))
        return (
            perda_pct >= self._cfg.perda_max_diaria_pct
            or perda_abs >= self._cfg.perda_absoluta_max_usdt
        )

    @property
    def pnl_dia(self) -> float:
        return self._pnl_dia
