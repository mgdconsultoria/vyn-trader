"""
API FastAPI — REST e WebSocket para dashboard React.
Desacoplada do motor; expõe estado e eventos em tempo real.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from config.settings import obter_configuracoes
from motor.motor_aplicacao import MotorAplicacao

motor: MotorAplicacao | None = None
clientes_ws: list[WebSocket] = []


def criar_app() -> FastAPI:
    """Factory da aplicação FastAPI."""
    cfg = obter_configuracoes()
    app = FastAPI(
        title="Vyn Trader API",
        description="API local para análise BTCUSDT Futures — modo paper por padrão",
        version="1.0.0",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[cfg.ui_url, "http://localhost:5173", "http://127.0.0.1:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.on_event("startup")
    async def startup() -> None:
        global motor
        motor = MotorAplicacao()
        await motor.iniciar()
        asyncio.create_task(_broadcast_loop())

    @app.on_event("shutdown")
    async def shutdown() -> None:
        if motor:
            await motor.parar()

    @app.get("/api/estado")
    async def obter_estado() -> dict[str, Any]:
        if not motor:
            return {"erro": "Motor não iniciado"}
        estado = motor.obter_estado_completo()
        llm = await motor._llm.verificar_status()
        estado["llm"] = llm
        saude = await motor._saude.verificar_tudo()
        estado["saude"] = saude
        return estado

    @app.get("/api/metricas")
    async def obter_metricas() -> dict:
        return motor._metricas.snapshot() if motor else {}

    @app.get("/api/trades")
    async def obter_trades() -> list:
        if not motor:
            return []
        trades = await motor._repo.listar_trades_recentes()
        return [t.model_dump(mode="json") for t in trades]

    @app.get("/api/health")
    async def health() -> dict:
        if not motor:
            return {"status": "iniciando"}
        s = await motor._saude.verificar_tudo()
        return {"status": "ok" if s["saudavel"] else "degradado", **s}

    @app.websocket("/ws/eventos")
    async def websocket_eventos(websocket: WebSocket) -> None:
        await websocket.accept()
        clientes_ws.append(websocket)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            clientes_ws.remove(websocket)

    return app


async def _broadcast_loop() -> None:
    """Envia snapshot periódico aos clientes WS."""
    while motor:
        await asyncio.sleep(2)
        if not clientes_ws:
            continue
        estado = motor.obter_estado_completo()
        try:
            llm = await motor._llm.verificar_status()
            estado["llm"] = llm
        except Exception:
            pass
        mensagem = json.dumps({"tipo": "atualizacao_ui", "dados": estado}, default=str)
        desconectados = []
        for ws in clientes_ws:
            try:
                await ws.send_text(mensagem)
            except Exception:
                desconectados.append(ws)
        for ws in desconectados:
            if ws in clientes_ws:
                clientes_ws.remove(ws)


app = criar_app()
