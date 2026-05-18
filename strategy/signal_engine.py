"""
Motor de sinais multi-timeframe por confluência.
Produz LONG, SHORT ou NEUTRO com confiança e explicação.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

from config.settings import obter_configuracoes
from data.market_data_service import ServicoDadosMercado
from storage.models import Sinal
from strategy.entry_finder import encontrar_niveis_entrada
from strategy.multi_timeframe_strategy import avaliar_confluencia


class MotorSinais:
    """
    Avalia confluência 15m→5m→1m→1s e gera Sinal tipado.
    Função pura em relação a execução — não envia ordens.
    """

    def __init__(self, servico_dados: ServicoDadosMercado) -> None:
        self._servico = servico_dados
        self._cfg = obter_configuracoes()
        self._ultimo_sinal: Sinal | None = None

    def avaliar(self) -> Sinal:
        """Gera sinal atual baseado no snapshot de mercado."""
        snapshot = self._servico.snapshot_completo()
        resultado = avaliar_confluencia(snapshot, self._cfg)

        direcao = resultado["direcao"]
        confianca = resultado["confianca"]
        entrada, stop, take, rr = None, None, None, None

        if direcao in ("LONG", "SHORT") and confianca >= self._cfg.confianca_minima:
            niveis = encontrar_niveis_entrada(
                self._servico,
                direcao,
                self._cfg,
            )
            entrada = niveis.get("entrada")
            stop = niveis.get("stop")
            take = niveis.get("take")
            rr = niveis.get("risco_retorno")

            if rr is not None and rr < self._cfg.rr_minimo:
                direcao = "NEUTRO"
                resultado["motivo_detalhado"]["cenario_rejeitado"] = (
                    f"RR {rr:.2f} abaixo do mínimo {self._cfg.rr_minimo}"
                )
                confianca = min(confianca, 40)

        sinal = Sinal(
            direcao=direcao,
            confianca=confianca,
            entrada_sugerida=entrada,
            stop_loss=stop,
            take_profit=take,
            risco_retorno=rr,
            motivo_detalhado=resultado.get("motivo_detalhado", {}),
            indicadores_snapshot=snapshot.get("indicadores", {}),
        )
        self._ultimo_sinal = sinal
        return sinal

    @property
    def ultimo_sinal(self) -> Sinal | None:
        return self._ultimo_sinal
