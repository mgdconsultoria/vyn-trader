---
layout: default
title: Risco
---

# Gestão de risco

## Princípios

1. Preservação de capital acima de lucro
2. Todo sinal é probabilidade, não certeza
3. Paper trading obrigatório no início
4. LLM nunca executa ordens

## Bloqueios automáticos

O sistema **não abre** posição se:

- Drawdown diário excedido
- Spread alto
- Dados atrasados
- WebSocket instável
- Confiança abaixo do mínimo
- RR abaixo do mínimo
- Mercado lateral (15m)
- Cooldown / limite de trades
- Revenge trading detectado
- Posição já aberta na mesma direção

## Stop e take

**Obrigatórios** em toda entrada. Entradas sem stop são rejeitadas com código `SEM_STOP_TAKE`.

## Aviso legal

Este software não constitui aconselhamento financeiro. Use por sua conta e risco.
