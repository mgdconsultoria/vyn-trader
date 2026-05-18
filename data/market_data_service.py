"""
Serviço de dados de mercado com buffers por timeframe.
Mantém janela de 6 horas e cache de indicadores.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from config.settings import obter_configuracoes
from indicators.atr import calcular_atr
from indicators.ema import calcular_emas
from indicators.rsi import calcular_rsi
from indicators.support_resistance import calcular_suporte_resistencia
from indicators.volume import calcular_volume_relativo
from indicators.vwap import calcular_vwap
from storage.models import MarketCandle
from util.logs import obter_logger

logger = obter_logger("data.market_data_service")

BARRAS_POR_TIMEFRAME = {
    "1s": 6 * 3600,
    "1m": 6 * 60,
    "5m": 6 * 12,
    "15m": 6 * 4,
}


class ServicoDadosMercado:
    """
    Armazena candles por timeframe e expõe snapshots de indicadores.
    Atualização incremental — sem recálculo completo desnecessário.
    """

    def __init__(self) -> None:
        self._cfg = obter_configuracoes()
        self._buffers: dict[str, list[MarketCandle]] = defaultdict(list)
        self._cache_indicadores: dict[str, dict] = {}
        self._preco_atual: Decimal = Decimal("0")
        self._spread_bps: float = 0.0
        self._ultima_atualizacao: datetime | None = None

    def definir_preco_atual(self, preco: Decimal, spread_bps: float = 0.0) -> None:
        """Atualiza preço mark para PnL e paper trading."""
        self._preco_atual = preco
        self._spread_bps = spread_bps
        self._ultima_atualizacao = datetime.now(timezone.utc)

    @property
    def preco_atual(self) -> Decimal:
        return self._preco_atual

    @property
    def spread_bps(self) -> float:
        return self._spread_bps

    def obter_candles(self, timeframe: str) -> list[MarketCandle]:
        """Retorna cópia dos candles do timeframe."""
        return list(self._buffers.get(timeframe, []))

    def adicionar_candle(self, candle: MarketCandle) -> bool:
        """
        Adiciona ou atualiza candle no buffer.
        Retorna True se candle fechado foi commitado.
        """
        tf = candle.timeframe
        max_barras = BARRAS_POR_TIMEFRAME.get(tf, 500)
        buffer = self._buffers[tf]

        if buffer and buffer[-1].fechamento_ts == candle.fechamento_ts and not candle.fechado:
            buffer[-1] = candle
            return False

        if buffer and buffer[-1].fechamento_ts == candle.fechamento_ts and candle.fechado:
            buffer[-1] = candle
        elif not buffer or buffer[-1].fechamento_ts < candle.fechamento_ts:
            buffer.append(candle)

        if len(buffer) > max_barras:
            self._buffers[tf] = buffer[-max_barras:]

        self.definir_preco_atual(candle.fechamento, self._spread_bps)
        self._invalidar_cache(tf)
        return candle.fechado

    def dados_atrasados(self) -> bool:
        """Verifica staleness dos dados."""
        if not self._ultima_atualizacao:
            return True
        limite = timedelta(seconds=self._cfg.candle_stale_segundos)
        return datetime.now(timezone.utc) - self._ultima_atualizacao > limite

    def calcular_indicadores_timeframe(self, timeframe: str) -> dict:
        """Calcula indicadores com cache por timeframe."""
        if timeframe in self._cache_indicadores:
            return self._cache_indicadores[timeframe]

        candles = self.obter_candles(timeframe)
        emas = calcular_emas(candles)
        indicadores = {
            **emas,
            "rsi": calcular_rsi(candles),
            "vwap": calcular_vwap(candles),
            "atr": calcular_atr(candles),
            "volume_relativo": calcular_volume_relativo(candles),
            **calcular_suporte_resistencia(candles),
            "preco": candles[-1].fechamento if candles else None,
        }
        self._cache_indicadores[timeframe] = indicadores
        return indicadores

    def snapshot_completo(self) -> dict:
        """Snapshot multi-timeframe para estratégia e UI."""
        tendencias = {}
        for tf in self._cfg.lista_timeframes():
            ind = self.calcular_indicadores_timeframe(tf)
            tendencias[tf] = self._calcular_vies(tf, ind)

        return {
            "preco_atual": str(self._preco_atual),
            "spread_bps": self._spread_bps,
            "tendencias": tendencias,
            "indicadores": {
                tf: {k: str(v) if isinstance(v, Decimal) else v for k, v in self.calcular_indicadores_timeframe(tf).items()}
                for tf in self._cfg.lista_timeframes()
            },
            "candles_1m": [
                {
                    "ts": c.fechamento_ts.isoformat(),
                    "o": float(c.abertura),
                    "h": float(c.maxima),
                    "l": float(c.minima),
                    "c": float(c.fechamento),
                    "v": float(c.volume),
                }
                for c in self.obter_candles("1m")[-120:]
            ],
        }

    def _invalidar_cache(self, timeframe: str) -> None:
        self._cache_indicadores.pop(timeframe, None)

    def _calcular_vies(self, timeframe: str, ind: dict) -> dict:
        """Determina direção e força da tendência por TF."""
        ema9, ema21, ema200 = ind.get("ema_9"), ind.get("ema_21"), ind.get("ema_200")
        preco = ind.get("preco")
        vwap = ind.get("vwap")

        direcao = "LATERAL"
        forca = 30.0

        if ema9 and ema21 and ema200:
            if ema9 > ema21 > ema200:
                direcao = "ALTA"
                forca = 75.0
            elif ema9 < ema21 < ema200:
                direcao = "BAIXA"
                forca = 75.0

        if preco and vwap:
            if preco > vwap and direcao == "ALTA":
                forca = min(100, forca + 10)
            elif preco < vwap and direcao == "BAIXA":
                forca = min(100, forca + 10)

        return {"direcao": direcao, "forca": forca, "timeframe": timeframe}
