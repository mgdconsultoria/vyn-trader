"""
Auditor LLM com debounce, throttle e cooldown.
Nunca executa ordens — apenas contextualiza sinais.
"""

from __future__ import annotations

import hashlib
from datetime import datetime, timezone

from config.settings import obter_configuracoes
from llm.ollama_client import ClienteOllama
from llm.prompt_manager import VERSAO_PROMPT, montar_prompt_auditoria
from llm.response_validator import validar_resposta_llm
from storage.models import LLMDecision, Sinal
from util.logs import obter_logger, registrar_evento

logger = obter_logger("llm.llm_auditor")


class AuditorLLM:
    """
    Aciona Ollama apenas em gatilhos válidos.
    Proteção contra spam de inferência.
    """

    def __init__(self) -> None:
        self._cfg = obter_configuracoes()
        self._cliente = ClienteOllama()
        self._ultima_chamada: datetime | None = None
        self._ultimo_hash: str | None = None
        self._chamadas_hora: list[datetime] = []
        self._online: bool | None = None
        self._ultima_decisao: LLMDecision | None = None

    async def verificar_status(self) -> dict:
        """Status para dashboard."""
        self._online = await self._cliente.verificar_online()
        return {
            "online": self._online,
            "modelo": self._cfg.ollama_model,
            "url": self._cfg.ollama_base_url,
            "habilitado": self._cfg.use_llm_auditor,
        }

    async def auditar_sinal(self, sinal: Sinal, snapshot: dict) -> LLMDecision | None:
        """
        Audita sinal se políticas de throttle permitirem.
        Retorna None se LLM desabilitado, offline ou resposta inválida.
        """
        if not self._cfg.use_llm_auditor:
            return None

        if not await self._pode_chamar(sinal, snapshot):
            return None

        contexto = {
            "sinal": sinal.model_dump(mode="json"),
            "mercado": {
                "preco": snapshot.get("preco_atual"),
                "tendencias": snapshot.get("tendencias"),
            },
        }
        hash_ctx = hashlib.sha256(
            str(contexto).encode()
        ).hexdigest()[:16]

        try:
            prompt = montar_prompt_auditoria(contexto)
            texto, tempo_ms = await self._cliente.gerar(prompt)
            decisao = validar_resposta_llm(
                texto,
                self._cfg.ollama_model,
                hash_ctx,
                tempo_ms,
            )
            self._registrar_chamada(hash_ctx)
            if decisao:
                self._ultima_decisao = decisao
                registrar_evento(
                    "llm.llm_auditor",
                    "llm_resposta_valida",
                    motivo=decisao.explicacao[:200],
                )
            return decisao
        except Exception as erro:
            logger.warning("Auditoria LLM falhou (sistema continua): %s", erro)
            self._online = False
            return None

    async def _pode_chamar(self, sinal: Sinal, snapshot: dict) -> bool:
        """Debounce, throttle e cooldown."""
        agora = datetime.now(timezone.utc)

        if self._cfg.llm_auditoria_obrigatoria:
            if not await self._cliente.verificar_online():
                registrar_evento(
                    "llm.llm_auditor",
                    "llm_offline",
                    motivo="Ollama offline e auditoria obrigatória",
                )
                return False

        if sinal.direcao == "NEUTRO":
            return False

        self._chamadas_hora = [
            t for t in self._chamadas_hora
            if (agora - t).total_seconds() < 3600
        ]
        if len(self._chamadas_hora) >= self._cfg.llm_max_chamadas_hora:
            return False

        if self._ultima_chamada:
            seg = (agora - self._ultima_chamada).total_seconds()
            if seg < self._cfg.llm_debounce_segundos:
                return False
            if seg < self._cfg.llm_cooldown_segundos and self._ultimo_hash:
                return False

        return True

    def _registrar_chamada(self, hash_ctx: str) -> None:
        agora = datetime.now(timezone.utc)
        self._ultima_chamada = agora
        self._ultimo_hash = hash_ctx
        self._chamadas_hora.append(agora)

    @property
    def ultima_decisao(self) -> LLMDecision | None:
        return self._ultima_decisao
