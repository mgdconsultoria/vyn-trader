"""
Sistema de logs estruturados em português.
Registra timestamp, nível, módulo, evento, contexto, decisão e motivo.
"""

from __future__ import annotations

import json
import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from config.settings import obter_configuracoes


def configurar_logs() -> None:
    """Configura handlers de arquivo rotativo e console."""
    cfg = obter_configuracoes()
    nivel = getattr(logging, cfg.log_nivel.upper(), logging.INFO)

    Path(cfg.log_arquivo).parent.mkdir(parents=True, exist_ok=True)

    formato = (
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        if not cfg.log_formato_json
        else None
    )

    root = logging.getLogger()
    root.setLevel(nivel)
    root.handlers.clear()

    handler_arquivo = RotatingFileHandler(
        cfg.log_arquivo,
        maxBytes=cfg.log_rotacao_mb * 1024 * 1024,
        backupCount=cfg.log_backup_count,
        encoding="utf-8",
    )
    handler_console = logging.StreamHandler(sys.stdout)

    if formato:
        fmt = logging.Formatter(formato)
        handler_arquivo.setFormatter(fmt)
        handler_console.setFormatter(fmt)

    root.addHandler(handler_arquivo)
    root.addHandler(handler_console)


def obter_logger(modulo: str) -> logging.Logger:
    """Retorna logger nomeado pelo módulo."""
    return logging.getLogger(modulo)


def registrar_evento(
    modulo: str,
    evento: str,
    nivel: int = logging.INFO,
    decisao: str | None = None,
    motivo: str | None = None,
    contexto: dict[str, Any] | None = None,
) -> None:
    """Registra evento estruturado para auditoria."""
    cfg = obter_configuracoes()
    logger = obter_logger(modulo)
    payload = {
        "evento": evento,
        "decisao": decisao,
        "motivo": motivo,
        "contexto": contexto or {},
    }
    mensagem = json.dumps(payload, ensure_ascii=False) if cfg.log_formato_json else (
        f"evento={evento} decisao={decisao} motivo={motivo} contexto={contexto}"
    )
    logger.log(nivel, mensagem)
