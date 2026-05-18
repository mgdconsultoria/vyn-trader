"""
Gerenciador de prompts para auditoria contextual.
Versão dos prompts para rastreabilidade.
"""

from __future__ import annotations

import json

VERSAO_PROMPT = "1.0.0"


def montar_prompt_auditoria(contexto: dict) -> str:
    """
    Monta prompt em português pedindo JSON estruturado.
    O LLM NÃO deve sugerir execução de ordens.
    """
    return f"""Você é um auditor de trading algorítmico. Analise o contexto abaixo e responda APENAS em JSON válido.

REGRAS:
- Nunca sugira executar ordens.
- Trate o sinal como probabilidade, não certeza.
- Responda em português no campo explicacao.

Schema obrigatório:
{{
  "parecer": "CONCORDA" | "DISCORDA" | "NEUTRO" | "INCONCLUSIVO",
  "confianca_ajustada": número 0-100 ou null,
  "explicacao": "texto",
  "inconsistencias": ["lista"],
  "fatores_contextuais": ["lista"]
}}

Contexto:
{json.dumps(contexto, ensure_ascii=False, indent=2)}
"""
