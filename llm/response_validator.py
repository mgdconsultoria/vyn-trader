"""
Validação estrutural das respostas do LLM via Pydantic.
Respostas inválidas nunca bloqueiam o sistema.
"""

from __future__ import annotations

import json
import re

from pydantic import ValidationError

from storage.models import LLMDecision, LLMRespostaSchema
from util.logs import obter_logger

logger = obter_logger("llm.response_validator")


def validar_resposta_llm(
    texto: str,
    modelo: str,
    hash_contexto: str,
    tempo_ms: int,
) -> LLMDecision | None:
    """
    Extrai JSON da resposta e valida schema.
    Retorna None se inválido — sistema continua operando.
    """
    try:
        dados = _extrair_json(texto)
        schema = LLMRespostaSchema.model_validate(dados)
        return LLMDecision(
            modelo=modelo,
            prompt_versao="1.0.0",
            entrada_contexto_hash=hash_contexto,
            parecer=schema.parecer,
            confianca_ajustada=schema.confianca_ajustada,
            explicacao=schema.explicacao,
            inconsistencias=schema.inconsistencias,
            tempo_inferencia_ms=tempo_ms,
            valido=True,
        )
    except (ValidationError, json.JSONDecodeError, ValueError) as erro:
        logger.warning("Resposta LLM inválida ignorada: %s", erro)
        return None


def _extrair_json(texto: str) -> dict:
    """Extrai objeto JSON de resposta possivelmente com markdown."""
    texto = texto.strip()
    match = re.search(r"\{[\s\S]*\}", texto)
    if not match:
        raise ValueError("JSON não encontrado na resposta")
    return json.loads(match.group())
