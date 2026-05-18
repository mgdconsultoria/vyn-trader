"""
Máquina de estados operacional do Vyn Trader.
Todas transições são registradas em log.
"""

from __future__ import annotations

from enum import Enum

from util.logs import registrar_evento


class EstadoSistema(str, Enum):
    INICIALIZANDO = "INICIALIZANDO"
    SINCRONIZANDO_DADOS = "SINCRONIZANDO_DADOS"
    ANALISANDO = "ANALISANDO"
    AGUARDANDO_ENTRADA = "AGUARDANDO_ENTRADA"
    POSICAO_ABERTA = "POSICAO_ABERTA"
    BLOQUEADO_RISCO = "BLOQUEADO_RISCO"
    ERRO = "ERRO"
    RECONECTANDO = "RECONECTANDO"


class MaquinaEstados:
    """Gerencia transições de estado com logging."""

    def __init__(self) -> None:
        self._estado = EstadoSistema.INICIALIZANDO
        self._modo = "PAPER"

    @property
    def estado(self) -> EstadoSistema:
        return self._estado

    @property
    def modo(self) -> str:
        return self._modo

    def definir_modo(self, modo: str) -> None:
        self._modo = modo

    def transicionar(self, novo: EstadoSistema, motivo: str) -> None:
        if novo == self._estado:
            return
        anterior = self._estado
        self._estado = novo
        registrar_evento(
            "motor.maquina_estados",
            "estado_alterado",
            decisao=novo.value,
            motivo=motivo,
            contexto={"anterior": anterior.value, "novo": novo.value},
        )
