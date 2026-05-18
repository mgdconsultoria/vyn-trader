---
layout: default
title: API
---

# API REST e WebSocket

Base: `http://127.0.0.1:8000`

## REST

### `GET /api/estado`

Snapshot completo: sinal, mercado, posições, métricas, logs.

### `GET /api/metricas`

Métricas internas (uptime, sinais, winrate).

### `GET /api/trades`

Histórico recente de trades.

### `GET /api/health`

Status Binance e Ollama.

## WebSocket

### `WS /ws/eventos`

Envia a cada ~2s:

```json
{
  "tipo": "atualizacao_ui",
  "dados": { ... estado completo ... }
}
```

## OpenAPI

Documentação interativa: `http://127.0.0.1:8000/docs`
