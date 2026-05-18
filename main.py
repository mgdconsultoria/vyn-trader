#!/usr/bin/env python3
"""
Ponto de entrada do Vyn Trader.
Inicia API FastAPI com motor de trading em paper mode por padrão.

Uso:
    python main.py
    uvicorn api.app:app --host 127.0.0.1 --port 8000
"""

from __future__ import annotations

import uvicorn

from config.settings import obter_configuracoes
from util.logs import configurar_logs, obter_logger

configurar_logs()
logger = obter_logger("main")


def main() -> None:
    """Inicia servidor ASGI."""
    cfg = obter_configuracoes()
    logger.info(
        "Iniciando Vyn Trader — modo=%s enable_real=%s",
        cfg.modo_padrao,
        cfg.enable_real_trading,
    )
    if cfg.enable_real_trading:
        logger.warning(
            "ENABLE_REAL_TRADING=true — confirme que todas as proteções estão ativas!"
        )
    else:
        logger.info("Paper trading ativo — nenhuma ordem real será enviada")

    uvicorn.run(
        "api.app:app",
        host=cfg.api_host,
        port=cfg.api_port,
        reload=False,
    )


if __name__ == "__main__":
    main()
