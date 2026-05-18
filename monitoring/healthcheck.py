"""
Healthcheck de componentes críticos.
"""

from __future__ import annotations

from data.binance_client import ClienteBinance
from llm.ollama_client import ClienteOllama


class VerificadorSaude:
    """Verifica Binance e Ollama."""

    def __init__(self) -> None:
        self._binance = ClienteBinance()
        self._ollama = ClienteOllama()

    async def verificar_tudo(self) -> dict:
        binance_ok = await self._binance.testar_conexao()
        ollama_ok = await self._ollama.verificar_online()
        return {
            "binance": binance_ok,
            "ollama": ollama_ok,
            "saudavel": binance_ok,
        }

    async def fechar(self) -> None:
        await self._binance.fechar()
