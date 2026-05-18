"""
Inicialização do banco SQLite assíncrono.
"""

from __future__ import annotations

from pathlib import Path

import aiosqlite

from config.settings import obter_configuracoes

SCHEMA = """
CREATE TABLE IF NOT EXISTS posicoes (
    id TEXT PRIMARY KEY,
    simbolo TEXT NOT NULL,
    direcao TEXT NOT NULL,
    tamanho TEXT NOT NULL,
    preco_entrada TEXT NOT NULL,
    stop_loss TEXT NOT NULL,
    take_profit TEXT NOT NULL,
    alavancagem INTEGER,
    aberta_em TEXT NOT NULL,
    modo TEXT NOT NULL,
    pnl_nao_realizado TEXT,
    status TEXT NOT NULL,
    fechada_em TEXT,
    pnl_realizado TEXT
);

CREATE TABLE IF NOT EXISTS trades (
    id TEXT PRIMARY KEY,
    posicao_id TEXT NOT NULL,
    lado TEXT NOT NULL,
    preco TEXT NOT NULL,
    quantidade TEXT NOT NULL,
    taxa TEXT,
    slippage TEXT,
    executado_em TEXT NOT NULL,
    tipo TEXT NOT NULL,
    pnl_realizado TEXT
);

CREATE TABLE IF NOT EXISTS sinais (
    id TEXT PRIMARY KEY,
    criado_em TEXT NOT NULL,
    direcao TEXT NOT NULL,
    confianca REAL,
    entrada_sugerida TEXT,
    stop_loss TEXT,
    take_profit TEXT,
    risco_retorno REAL,
    motivo_detalhado TEXT,
    indicadores_snapshot TEXT
);

CREATE TABLE IF NOT EXISTS eventos_risco (
    id TEXT PRIMARY KEY,
    criado_em TEXT NOT NULL,
    tipo TEXT NOT NULL,
    severidade TEXT NOT NULL,
    mensagem TEXT NOT NULL,
    contexto TEXT,
    bloqueio_ativo INTEGER
);

CREATE TABLE IF NOT EXISTS decisoes_llm (
    id TEXT PRIMARY KEY,
    criado_em TEXT NOT NULL,
    modelo TEXT,
    prompt_versao TEXT,
    entrada_contexto_hash TEXT,
    parecer TEXT,
    confianca_ajustada REAL,
    explicacao TEXT,
    inconsistencias TEXT,
    tempo_inferencia_ms INTEGER,
    valido INTEGER
);

CREATE TABLE IF NOT EXISTS estado_aplicacao (
    chave TEXT PRIMARY KEY,
    valor TEXT NOT NULL
);
"""


async def obter_conexao() -> aiosqlite.Connection:
    """Abre conexão e garante schema."""
    cfg = obter_configuracoes()
    Path(cfg.caminho_banco).parent.mkdir(parents=True, exist_ok=True)
    conexao = await aiosqlite.connect(cfg.caminho_banco)
    await conexao.executescript(SCHEMA)
    await conexao.commit()
    return conexao
