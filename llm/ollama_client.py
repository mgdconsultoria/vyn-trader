"""
Cliente HTTP assíncrono para Ollama local.
"""

from __future__ import annotations

import time

import httpx

from config.settings import obter_configuracoes
from util.logs import obter_logger

logger = obter_logger("llm.ollama_client")


class ClienteOllama:
    """Comunicação com API Ollama em localhost."""

    def __init__(self) -> None:
        self._cfg = obter_configuracoes()

    async def verificar_online(self) -> bool:
        """Verifica se Ollama está acessível."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as cliente:
                resposta = await cliente.get(f"{self._cfg.ollama_base_url}/api/tags")
                return resposta.status_code == 200
        except httpx.HTTPError:
            return False

    async def gerar(self, prompt: str) -> tuple[str, int]:
        """
        Gera resposta do modelo configurado.
        Retorna texto e tempo de inferência em ms.
        """
        inicio = time.perf_counter()
        payload = {
            "model": self._cfg.ollama_model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": self._cfg.llm_temperatura},
            "format": "json",
        }
        async with httpx.AsyncClient(
            timeout=float(self._cfg.llm_timeout_segundos)
        ) as cliente:
            for tentativa in range(self._cfg.llm_max_retries + 1):
                try:
                    resposta = await cliente.post(
                        f"{self._cfg.ollama_base_url}/api/generate",
                        json=payload,
                    )
                    resposta.raise_for_status()
                    texto = resposta.json().get("response", "")
                    ms = int((time.perf_counter() - inicio) * 1000)
                    return texto, ms
                except httpx.HTTPError as erro:
                    logger.warning("Ollama tentativa %s falhou: %s", tentativa + 1, erro)
                    if tentativa >= self._cfg.llm_max_retries:
                        raise
        return "", 0
