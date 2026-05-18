"""
Gerenciador de risco central.
Valida TODAS as regras antes de aprovar entrada.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from config.settings import obter_configuracoes
from data.market_data_service import ServicoDadosMercado
from risk.drawdown_guard import GuardaDrawdown
from risk.leverage_guard import GuardaAlavancagem
from risk.position_sizer import calcular_tamanho_posicao
from storage.models import Position, Sinal
from util.logs import registrar_evento


class ResultadoRiscoEnum(str, Enum):
    APROVADO = "APROVADO"
    REJEITADO = "REJEITADO"
    BLOQUEIO_TEMPORARIO = "BLOQUEIO_TEMPORARIO"


@dataclass
class ResultadoRisco:
    """Resultado da avaliação de risco."""

    status: ResultadoRiscoEnum
    motivo: str
    codigo: str
    tamanho_sugerido: float | None = None


class GerenciadorRisco:
    """
    Avalia entradas contra limites de perda, spread, volatilidade e overtrading.
  Bloqueia revenge trading e entradas sem stop/take.
    """

    def __init__(self, servico_dados: ServicoDadosMercado) -> None:
        self._cfg = obter_configuracoes()
        self._servico = servico_dados
        self._drawdown = GuardaDrawdown()
        self._alavancagem = GuardaAlavancagem()
        self._trades_hoje = 0
        self._ultimo_trade_em: datetime | None = None
        self._entradas_seguidas = 0
        self._ultima_direcao: str | None = None
        self._ultimo_stop_em: datetime | None = None
        self._bloqueios_ativos: list[str] = []

    @property
    def bloqueios_ativos(self) -> list[str]:
        return list(self._bloqueios_ativos)

    def registrar_trade_fechado(self, pnl: float, foi_stop: bool, direcao: str) -> None:
        """Atualiza contadores após fechamento."""
        self._trades_hoje += 1
        self._ultimo_trade_em = datetime.now(timezone.utc)
        if foi_stop:
            self._ultimo_stop_em = self._ultimo_trade_em
        self._drawdown.registrar_pnl(pnl)

    def avaliar_entrada(
        self,
        sinal: Sinal,
        posicoes_abertas: list[Position],
        equity: float,
        estado_maquina: str,
        ws_instavel: bool = False,
    ) -> ResultadoRisco:
        """Executa checklist completo de risco."""
        self._bloqueios_ativos.clear()

        verificacoes = [
            self._verificar_estado(estado_maquina),
            self._verificar_sinal_basico(sinal),
            self._verificar_drawdown(equity),
            self._verificar_dados(),
            self._verificar_ws(ws_instavel),
            self._verificar_posicoes(posicoes_abertas, sinal),
            self._verificar_limites_operacionais(),
            self._verificar_mercado(sinal),
            self._verificar_revenge(sinal),
        ]

        for resultado in verificacoes:
            if resultado.status != ResultadoRiscoEnum.APROVADO:
                self._bloqueios_ativos.append(resultado.codigo)
                registrar_evento(
                    "risk.risk_manager",
                    "entrada_rejeitada",
                    decisao=resultado.status.value,
                    motivo=resultado.motivo,
                    contexto={"codigo": resultado.codigo},
                )
                return resultado

        tamanho = calcular_tamanho_posicao(
            equity,
            float(sinal.entrada_sugerida),
            float(sinal.stop_loss),
            self._cfg,
        )
        ok_lev, motivo_lev = self._alavancagem.validar(tamanho, float(sinal.entrada_sugerida))
        if not ok_lev:
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                motivo_lev,
                "ALAVANCAGEM_EXCEDIDA",
            )

        return ResultadoRisco(
            ResultadoRiscoEnum.APROVADO,
            "Entrada aprovada pelo gerenciador de risco",
            "OK",
            tamanho_sugerido=tamanho,
        )

    def _verificar_estado(self, estado: str) -> ResultadoRisco:
        bloqueados = {"BLOQUEADO_RISCO", "ERRO", "RECONECTANDO", "INICIALIZANDO", "SINCRONIZANDO_DADOS"}
        if estado in bloqueados:
            return ResultadoRisco(
                ResultadoRiscoEnum.BLOQUEIO_TEMPORARIO,
                f"Estado {estado} não permite novas entradas",
                "ESTADO_INVALIDO",
            )
        return ResultadoRisco(ResultadoRiscoEnum.APROVADO, "", "OK")

    def _verificar_sinal_basico(self, sinal: Sinal) -> ResultadoRisco:
        if sinal.direcao == "NEUTRO":
            return ResultadoRisco(ResultadoRiscoEnum.REJEITADO, "Sinal neutro", "SINAL_NEUTRO")
        if sinal.confianca < self._cfg.confianca_minima:
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                f"Confiança {sinal.confianca} abaixo do mínimo {self._cfg.confianca_minima}",
                "CONFIANCA_BAIXA",
            )
        if not sinal.stop_loss or not sinal.take_profit:
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                "Stop e take profit são obrigatórios",
                "SEM_STOP_TAKE",
            )
        if sinal.risco_retorno and sinal.risco_retorno < self._cfg.rr_minimo:
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                f"RR {sinal.risco_retorno} abaixo do mínimo",
                "RR_INSUFICIENTE",
            )
        return ResultadoRisco(ResultadoRiscoEnum.APROVADO, "", "OK")

    def _verificar_drawdown(self, equity: float) -> ResultadoRisco:
        if self._drawdown.atingiu_limite(equity):
            return ResultadoRisco(
                ResultadoRiscoEnum.BLOQUEIO_TEMPORARIO,
                "Drawdown diário excedeu o limite",
                "DRAWDOWN_DIARIO",
            )
        return ResultadoRisco(ResultadoRiscoEnum.APROVADO, "", "OK")

    def _verificar_dados(self) -> ResultadoRisco:
        if self._servico.dados_atrasados():
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                "Dados de mercado atrasados",
                "DADOS_ATRASADOS",
            )
        return ResultadoRisco(ResultadoRiscoEnum.APROVADO, "", "OK")

    def _verificar_ws(self, instavel: bool) -> ResultadoRisco:
        if instavel:
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                "Conexão WebSocket instável",
                "WS_INSTAVEL",
            )
        if self._servico.spread_bps > self._cfg.spread_maximo_bps:
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                f"Spread {self._servico.spread_bps:.2f} bps acima do limite",
                "SPREAD_ALTO",
            )
        return ResultadoRisco(ResultadoRiscoEnum.APROVADO, "", "OK")

    def _verificar_posicoes(self, posicoes: list[Position], sinal: Sinal) -> ResultadoRisco:
        if len(posicoes) >= self._cfg.max_ordens_simultaneas:
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                "Limite de ordens simultâneas atingido",
                "MAX_ORDENS",
            )
        for p in posicoes:
            if p.direcao == sinal.direcao:
                return ResultadoRisco(
                    ResultadoRiscoEnum.REJEITADO,
                    "Já existe posição na mesma direção",
                    "POSICAO_MESMA_DIRECAO",
                )
        return ResultadoRisco(ResultadoRiscoEnum.APROVADO, "", "OK")

    def _verificar_limites_operacionais(self) -> ResultadoRisco:
        if self._trades_hoje >= self._cfg.max_trades_dia:
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                "Limite diário de trades atingido",
                "MAX_TRADES_DIA",
            )
        if self._ultimo_trade_em:
            seg = (datetime.now(timezone.utc) - self._ultimo_trade_em).total_seconds()
            if seg < self._cfg.cooldown_entre_trades_seg:
                return ResultadoRisco(
                    ResultadoRiscoEnum.REJEITADO,
                    f"Cooldown ativo ({int(seg)}s)",
                    "COOLDOWN",
                )
        if self._entradas_seguidas >= self._cfg.max_entradas_seguidas:
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                "Máximo de entradas seguidas atingido",
                "ENTRADAS_SEGUIDAS",
            )
        return ResultadoRisco(ResultadoRiscoEnum.APROVADO, "", "OK")

    def _verificar_mercado(self, sinal: Sinal) -> ResultadoRisco:
        tend = sinal.motivo_detalhado.get("scores", {})
        ind_5m = self._servico.calcular_indicadores_timeframe("5m")
        atr = ind_5m.get("atr")
        if atr:
            atr_f = float(atr)
            if atr_f < self._cfg.atr_minimo or atr_f > self._cfg.atr_maximo:
                return ResultadoRisco(
                    ResultadoRiscoEnum.REJEITADO,
                    "Volatilidade ATR fora da faixa",
                    "ATR_FORA_FAIXA",
                )
        vies_15m = self._servico.snapshot_completo().get("tendencias", {}).get("15m", {})
        if self._cfg.bloquear_lateral and vies_15m.get("direcao") == "LATERAL":
            return ResultadoRisco(
                ResultadoRiscoEnum.REJEITADO,
                "Mercado lateral sem direção clara",
                "MERCADO_LATERAL",
            )
        return ResultadoRisco(ResultadoRiscoEnum.APROVADO, "", "OK")

    def _verificar_revenge(self, sinal: Sinal) -> ResultadoRisco:
        if self._ultimo_stop_em:
            seg = (datetime.now(timezone.utc) - self._ultimo_stop_em).total_seconds()
            if seg < self._cfg.revenge_cooldown_seg and self._ultima_direcao == sinal.direcao:
                return ResultadoRisco(
                    ResultadoRiscoEnum.REJEITADO,
                    "Proteção contra revenge trading",
                    "REVENGE_TRADING",
                )
        return ResultadoRisco(ResultadoRiscoEnum.APROVADO, "", "OK")
