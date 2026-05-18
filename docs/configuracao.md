---
layout: default
title: Configuração
---

# Configuração

Copie `config/env.example` para `.env` na raiz do projeto.

## Segurança (obrigatório)

| Variável | Padrão | Descrição |
|----------|--------|-----------|
| `ENABLE_REAL_TRADING` | `false` | Nunca `true` sem entender os riscos |
| `MODO_PADRAO` | `PAPER` | Modo inicial |
| `CONFIRMACAO_REAL_TRADING` | `false` | Segunda confirmação para real |

## Binance

| Variável | Descrição |
|----------|-----------|
| `BINANCE_API_KEY` | Apenas para trading real |
| `BINANCE_API_SECRET` | Apenas para trading real |
| `SIMBOLO` | `BTCUSDT` |

Dados públicos funcionam **sem chaves** em paper mode.

## Risco

| Variável | Padrão |
|----------|--------|
| `RISCO_MAX_POR_TRADE_PCT` | 0.5 |
| `PERDA_MAX_DIARIA_PCT` | 2 |
| `RR_MINIMO` | 1.5 |
| `CONFIANCA_MINIMA` | 65 |
| `MAX_TRADES_DIA` | 10 |

## LLM

| Variável | Padrão |
|----------|--------|
| `OLLAMA_BASE_URL` | http://localhost:11434 |
| `OLLAMA_MODEL` | qwen3:8b |
| `USE_LLM_AUDITOR` | true |
| `LLM_MAX_CHAMADAS_HORA` | 20 |

Veja o arquivo completo em `config/env.example`.
