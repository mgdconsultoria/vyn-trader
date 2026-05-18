---
layout: default
title: Arquitetura
---

# Arquitetura

```
Binance WS → websocket_manager → market_data_service
                                      ↓
                              signal_engine → risk_manager
                                      ↓
                              paper_broker / real_broker
                                      ↓
                              FastAPI → React Dashboard
```

## Módulos

| Pasta | Responsabilidade |
|-------|------------------|
| `data/` | REST, WebSocket, buffers 6h |
| `indicators/` | EMA, RSI, VWAP, ATR, volume, S/R |
| `strategy/` | Confluência multi-TF, entradas/saídas |
| `risk/` | Bloqueios, sizing, drawdown |
| `trading/` | Paper e real brokers |
| `llm/` | Ollama auditor (nunca executa ordens) |
| `events/` | Barramento pub/sub |
| `motor/` | Orquestração e máquina de estados |
| `api/` | FastAPI REST + WebSocket |

## Máquina de estados

`INICIALIZANDO` → `SINCRONIZANDO_DADOS` → `ANALISANDO` → `AGUARDANDO_ENTRADA` / `POSICAO_ABERTA`

Bloqueios: `BLOQUEADO_RISCO`, `ERRO`, `RECONECTANDO`

## Eventos principais

- `novo_candle`
- `sinal_detectado`
- `entrada_aprovada` / `entrada_rejeitada`
- `stop_atingido` / `take_atingido`

Consulte `SOFTWARE_CONTRACT.md` para especificação completa.
