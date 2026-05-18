---
layout: default
title: Uso
---

# Como utilizar

## Fluxo diário

1. Inicie o backend: `python main.py`
2. Inicie o frontend: `cd frontend && npm run dev`
3. Abra o dashboard e verifique:
   - Modo **PAPER**
   - Conexão Binance verde
   - Preço atualizando

## Interpretando o dashboard

### Painel de status

- **Estado do robô:** máquina de estados (ex: `AGUARDANDO_ENTRADA`)
- **Modo:** sempre `PAPER` por padrão

### Painel de sinal

- **LONG / SHORT / NEUTRO:** direção probabilística
- **Confiança:** 0–100; entradas exigem ≥ `CONFIANCA_MINIMA`
- **Stop / Take:** obrigatórios em toda entrada aprovada

### Logs de decisão

Cada linha explica **por que** entrou, rejeitou ou ficou neutro.

## Trading real (não recomendado para iniciantes)

Requer **todas** as condições:

1. `ENABLE_REAL_TRADING=true`
2. `CONFIRMACAO_REAL_TRADING=true`
3. API keys válidas
4. Confirmação manual no dashboard (futuro)
5. Limites de risco configurados

**O sistema foi projetado para estudo em paper trading.**

## Backtest

```bash
python -m tests.backtest.runner
python -m tests.backtest.runner --csv dados/btcusdt_1m.csv
```

Formato CSV: `timestamp,open,high,low,close,volume`
