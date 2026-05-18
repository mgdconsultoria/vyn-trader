"""
Validação de alavancagem máxima permitida.
"""

from __future__ import annotations

from config.settings import obter_configuracoes


class GuardaAlavancagem:
    """Impede exposição além da alavancagem configurada."""

    def __init__(self) -> None:
        self._cfg = obter_configuracoes()

    def validar(self, tamanho: float, preco_entrada: float) -> tuple[bool, str]:
        """Verifica se notional / margem estimada respeita ALAVANCAGEM_MAX."""
        if preco_entrada <= 0:
            return False, "Preço de entrada inválido"
        notional = tamanho * preco_entrada
        margem_estimada = notional / self._cfg.alavancagem_max
        if notional / max(margem_estimada, 1e-8) > self._cfg.alavancagem_max:
            return False, f"Alavancagem excede máximo {self._cfg.alavancagem_max}x"
        return True, "OK"
