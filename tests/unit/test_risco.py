"""Testes do gerenciador de risco."""

from decimal import Decimal

import pytest

from config.settings import Configuracoes
from data.market_data_service import ServicoDadosMercado
from risk.risk_manager import GerenciadorRisco, ResultadoRiscoEnum
from storage.models import Sinal


def test_rejeita_sinal_sem_stop():
    servico = ServicoDadosMercado()
    risco = GerenciadorRisco(servico)
    sinal = Sinal(direcao="LONG", confianca=80, stop_loss=None, take_profit=Decimal("1"))
    resultado = risco.avaliar_entrada(sinal, [], 10000, "AGUARDANDO_ENTRADA")
    assert resultado.status == ResultadoRiscoEnum.REJEITADO
    assert resultado.codigo == "SEM_STOP_TAKE"


def test_rejeita_confianca_baixa(sinal_long_valido):
    servico = ServicoDadosMercado()
    risco = GerenciadorRisco(servico)
    sinal_long_valido.confianca = 10
    resultado = risco.avaliar_entrada(sinal_long_valido, [], 10000, "AGUARDANDO_ENTRADA")
    assert resultado.codigo == "CONFIANCA_BAIXA"


def test_config_forca_paper():
    cfg = Configuracoes(enable_real_trading=False, confirmacao_real_trading=False)
    assert not cfg.trading_real_permitido()
