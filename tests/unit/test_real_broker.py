"""Trading real deve estar bloqueado por padrão."""

import pytest

from trading.real_broker import CorretoraReal, ExecucaoRealDesabilitadaError


def test_real_broker_bloqueado():
    with pytest.raises(ExecucaoRealDesabilitadaError):
        CorretoraReal()
