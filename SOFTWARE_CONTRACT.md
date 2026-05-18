# Contrato de Software — Vyn Trader

**Produto:** Aplicação de análise e operação assistida em BTCUSDT USD-M Futures (Binance)  
**Versão do contrato:** 1.0.0  
**Data:** 2026-05-18  
**Status:** Especificação normativa — implementação proibida até aprovação deste documento  
**Idioma normativo do projeto:** Português (pt-BR)

---

## Índice

1. [Visão geral](#1-visão-geral)
2. [Objetivo](#2-objetivo)
3. [Escopo](#3-escopo)
4. [Fora de escopo](#4-fora-de-escopo)
5. [Requisitos funcionais](#5-requisitos-funcionais)
6. [Requisitos não funcionais](#6-requisitos-não-funcionais)
7. [Arquitetura](#7-arquitetura)
8. [Stack técnica](#8-stack-técnica)
9. [Fluxo de dados](#9-fluxo-de-dados)
10. [Estratégia inicial](#10-estratégia-inicial)
11. [Gestão de risco](#11-gestão-de-risco)
12. [Paper trading](#12-paper-trading)
13. [Interface gráfica](#13-interface-gráfica)
14. [Modelo de dados](#14-modelo-de-dados)
15. [Configurações](#15-configurações)
16. [Segurança](#16-segurança)
17. [Logs e auditoria](#17-logs-e-auditoria)
18. [Backtest](#18-backtest)
19. [Testes](#19-testes)
20. [Roadmap](#20-roadmap)
21. [Critérios de aceite](#21-critérios-de-aceite)
22. [Limitações conhecidas](#22-limitações-conhecidas)
23. [Aviso de risco financeiro](#23-aviso-de-risco-financeiro)

---

## 1. Visão geral

O **Vyn Trader** é um sistema de software para **análise multi-timeframe** e **operação assistida** no par **BTCUSDT** no mercado **USD-M Futures** da Binance. O sistema conecta-se à exchange, ingere candles em múltiplos timeframes, calcula indicadores técnicos, identifica cenários probabilísticos de entrada LONG/SHORT, aplica regras rígidas de gerenciamento de risco e apresenta uma interface gráfica com transparência total das decisões.

**Princípio fundacional:** o foco principal **não** é maximizar lucro. O foco é:

- preservação de capital;
- redução de perdas;
- evitar entradas ruins;
- evitar overtrading;
- controle rígido de risco;
- transparência das decisões.

**Modo operacional inicial obrigatório:** simulação (paper trading). Execução real de ordens na exchange está **desativada por padrão** e exige múltiplas camadas de confirmação manual e configuração explícita.

**Natureza dos sinais:** todo sinal é tratado como **probabilidade estatística**, nunca como certeza. O sistema **jamais** promete lucro.

**Papel do LLM (Ollama local):** auditor contextual, interpretador e sumarizador. **Nunca** executor direto de ordens. O motor quantitativo opera de forma autônoma; o LLM é opcional e complementar.

**Horizonte operacional típico:** operações de curta duração entre **5 e 15 minutos**, com análise das **últimas 6 horas** de mercado como janela de contexto principal.

---

## 2. Objetivo

### 2.1 Objetivo principal

Fornecer uma plataforma local, observável e segura para:

1. Estudar operações rápidas em BTCUSDT Futures com análise multi-timeframe (1s, 1m, 5m, 15m).
2. Identificar **possíveis** pontos estratégicos de entrada LONG/SHORT com explicação detalhada.
3. Simular execução (paper trading) com realismo (taxas, slippage, spread, delay).
4. Monitorar posições simuladas com PnL em tempo real.
5. Bloquear proativamente cenários de risco elevado antes de qualquer entrada.

### 2.2 Objetivos secundários

- Permitir evolução futura para execução real com salvaguardas extremas.
- Oferecer backtest histórico com proteção contra overfitting e lookahead bias.
- Integrar auditoria contextual via LLM local (Ollama) sem dependência de APIs pagas externas.
- Manter baixa latência, baixo consumo de recursos e arquitetura desacoplada UI/engine.

### 2.3 Objetivos explícitos que o sistema NÃO persegue

- Garantir rentabilidade.
- Substituir julgamento humano em gestão de capital real sem supervisão.
- Operar como HFT de latência sub-milissegundo.
- Otimizar parâmetros automaticamente com dados futuros.

---

## 3. Escopo

### 3.1 Dentro do escopo (Fase 1 — contrato atual)

| Área | Descrição |
|------|-----------|
| Conectividade | Binance Futures USD-M, símbolo BTCUSDT |
| Dados de mercado | Candles 1s, 1m, 5m, 15m; janela de análise 6h |
| Indicadores | EMA, RSI, VWAP, ATR, volume, suporte/resistência |
| Estratégia | Confluência multi-timeframe (especificada na seção 10) |
| Risco | Regras obrigatórias, bloqueios, sizing, drawdown |
| Execução | Paper trading completo; real trading apenas com gates |
| UI | Dashboard React + backend FastAPI local |
| LLM | Ollama local, JSON validado, throttling/debounce |
| Persistência | SQLite; modelos e repositórios |
| Observabilidade | Métricas, logs estruturados, healthcheck, watchdog |
| Backtest | Motor histórico com custos realistas |
| Testes | Unitários, integração, backtest |

### 3.2 Entregáveis da implementação futura (referência)

- Código-fonte modular conforme árvore de diretórios (seção 7).
- Arquivo `config/env.example` documentado.
- Documentação de operação em português.
- Suite de testes pytest.
- Dashboard funcional em `localhost`.

### 3.3 Usuário-alvo

Trader/desenvolvedor que estuda scalping/day trade curto em BTCUSDT Futures, com ênfase em disciplina de risco e aprendizado auditável.

---

## 4. Fora de escopo

Os itens abaixo **não** fazem parte da Fase 1, salvo menção explícita em roadmap:

| Item | Motivo |
|------|--------|
| Múltiplos pares além de BTCUSDT | Complexidade e foco pedagógico |
| Spot, opções, coin-m futures | Escopo exchange limitado |
| Copy trading / social trading | Não alinhado ao objetivo |
| Otimização genética / ML preditivo | Risco de overfitting; fase futura opcional |
| Mobile nativo | UI web responsiva é suficiente na Fase 1 |
| Deploy cloud gerenciado | Sistema local-first |
| APIs pagas de LLM (OpenAI, etc.) | Requisito: Ollama local; externas opcionais futuras |
| Ordens reais sem confirmação explícita | Proibido por contrato |
| Promessas de performance / ROI | Proibido legal e tecnicamente |
| Trading 24/7 sem supervisão humana | Requer política operacional humana |
| Margin cross em múltiplos ativos | Apenas BTCUSDT isolado |

---

## 5. Requisitos funcionais

### RF-001 — Conexão Binance Futures

- O sistema deve conectar-se à API REST e WebSocket da Binance Futures USD-M.
- Deve autenticar apenas quando necessário (paper pode operar sem chaves para dados públicos; chaves exigidas para saldo/ordens reais).
- Deve validar conectividade no boot e emitir evento `conexao_binance_estabelecida` ou `conexao_binance_falhou`.

### RF-002 — Ingestão de candles multi-timeframe

- Timeframes obrigatórios: **1s**, **1m**, **5m**, **15m**.
- Janela mínima retida em memória/cache: **6 horas** equivalentes por timeframe (quantidade de barras calculada dinamicamente).
- Atualização prioritária via **WebSocket** (`kline` streams); REST apenas para backfill inicial e recuperação.
- Cada candle fechado deve emitir evento `novo_candle` com payload tipado.

### RF-003 — Cálculo de indicadores técnicos

Indicadores mínimos por módulo:

| Módulo | Indicadores |
|--------|-------------|
| `indicators/ema.py` | EMA 9, 21, 200 (configuráveis) |
| `indicators/rsi.py` | RSI 14 (período configurável) |
| `indicators/vwap.py` | VWAP sessão/dia conforme regra |
| `indicators/atr.py` | ATR 14 |
| `indicators/volume.py` | Volume relativo, médias |
| `indicators/support_resistance.py` | Zonas S/R por pivôs e toques |

- Indicadores devem ser **incrementais** (não recalcular série inteira a cada tick).
- Cache local por timeframe com invalidação em `novo_candle`.

### RF-004 — Motor de sinais multi-timeframe

- Deve produzir sinal: `LONG`, `SHORT` ou `NEUTRO`.
- Deve calcular: confiança (0–100), entrada sugerida, stop loss, take profit, razão risco/retorno.
- Deve registrar **motivo estruturado** (lista de fatores ponderados).
- Sinal inválido ou ambíguo → `NEUTRO` + log de rejeição.

### RF-005 — Gerenciamento de risco pré-entrada

Antes de aprovar entrada, validar **todas** as regras da seção 11. Falha → evento `entrada_rejeitada` com motivo codificado.

### RF-006 — Paper trading

- Simular abertura, fechamento, stop, take, trailing, break-even.
- Aplicar slippage, taxa, spread, delay configuráveis.
- Persistir trades e posições em SQLite.
- PnL líquido em tempo real.

### RF-007 — Real trading (gateado)

- Desativado se `ENABLE_REAL_TRADING=false` (padrão).
- Mesmo com `true`, exige checklist da seção 16.
- `real_broker.py` só instanciado após validação explícita.

### RF-008 — Interface gráfica

Conforme seção 13; atualização em tempo real via WebSocket do backend.

### RF-009 — LLM auditor (Ollama)

- Acionado apenas em condições da seção 6.4 e 7.5.
- Resposta JSON validada por Pydantic; inválida → ignorada, sistema continua.
- `USE_LLM_AUDITOR=false` → sistema opera sem LLM.

### RF-010 — Máquina de estados

Estados obrigatórios (seção 7.4); transições logadas.

### RF-011 — Bloqueios operacionais

Bloquear nova entrada quando (lista não exaustiva, detalhada na seção 11 e 16):

- drawdown diário excedido;
- spread alto;
- volatilidade anormal;
- dados atrasados;
- websocket instável;
- posição já aberta na mesma direção;
- risco/retorno abaixo do mínimo;
- confiança abaixo do mínimo;
- mercado lateral sem direção;
- componente crítico em falha.

### RF-012 — Logs de decisão

Toda decisão de entrada/saída/rejeição com contexto completo (seção 17).

### RF-013 — Backtest

Motor conforme seção 18.

### RF-014 — Métricas e dashboard

Exibir métricas internas em tempo real (seção 6.3).

### RF-015 — Recuperação pós-falha

Restaurar estado persistido; continuar monitorando posições abertas; bloquear novas entradas até saúde OK.

---

## 6. Requisitos não funcionais

### RNF-001 — Performance e latência

| Requisito | Meta orientativa |
|-----------|------------------|
| Latência processamento candle 1s | < 50 ms (p95 local) |
| Latência UI após evento | < 200 ms |
| Uso CPU em idle | < 15% (máquina referência 4 cores) |
| Uso memória | < 512 MB sem histórico estendido |
| Chamadas REST desnecessárias | Zero em steady-state |

**Estratégias obrigatórias:**

- WebSocket prioritário sobre polling.
- Atualização incremental de candles e indicadores.
- Sem recálculo completo de séries a cada tick.
- Processamento assíncio (`asyncio`).
- Filas internas de eventos com backpressure.
- Desacoplamento UI ↔ engine (comunicação via API/WS).

### RNF-002 — Concorrência

- 100% das operações I/O externas assíncronas.
- `asyncio` + filas `asyncio.Queue`.
- Timeouts em todas chamadas externas (Binance, Ollama, DB).
- Cancelamento seguro de tarefas no shutdown.
- Proibido bloquear o event loop com CPU-bound pesado (usar executor se necessário).

### RNF-003 — Disponibilidade e resiliência

- Reconexão automática WebSocket com backoff exponencial.
- Heartbeat de conectividade (ping/pong ou timestamp último evento).
- Watchdog de processos e detecção de congelamento.
- Detecção de atraso de candles (staleness).
- Fila de eventos resiliente (persistência opcional de eventos críticos).
- Fallback: LLM offline → continua sem auditoria contextual.

### RNF-004 — Observabilidade

Métricas internas obrigatórias:

- tempo médio inferência LLM;
- uso memória, CPU, GPU (se aplicável);
- latência websocket;
- candles processados por timeframe;
- sinais gerados / rejeitados;
- winrate simulado;
- drawdown;
- uptime;
- erros por módulo.

### RNF-005 — Segurança

Conforme seção 16 integral.

### RNF-006 — Manutenibilidade

- Código 100% em português (nomes, logs, comentários, UI).
- Comentários obrigatórios em funções importantes (seção 17.5 do contrato = requisito de implementação).
- Modularidade por domínio (árvore seção 7).
- Tipagem com Pydantic v2.

### RNF-007 — Testabilidade

- Injeção de dependências para brokers e clientes.
- Clock simulável em backtest.
- Fixtures de candles gravados.

### RNF-008 — Escalabilidade futura

- PostgreSQL como destino opcional (mesma interface repositório).
- Separação engine/API permite múltiplas instâncias futuras.

### 6.1 — Política de uso do LLM (normativa)

**Proibido chamar LLM:**

- a cada candle 1s;
- a cada tick de preço;
- continuamente em loop;
- para calcular indicadores;
- para decidir execução de ordem.

**Permitido chamar LLM (com debounce/throttle/cooldown):**

| Gatilho | Descrição |
|---------|-----------|
| `possivel_entrada` | Sinal quantitativo ≥ limiar e risco pré-aprovado |
| `mudanca_relevante` | Mudança de tendência 15m ou rompimento estrutural |
| `conflito_sinais` | Divergência entre timeframes |
| `auditoria_contextual` | Solicitação manual via UI ou schedule ≥ cooldown |

**Proteções obrigatórias:**

- debounce: 30 s (configurável `LLM_DEBOUNCE_SEGUNDOS`);
- throttle: máx. N chamadas por hora (`LLM_MAX_CHAMADAS_HORA`);
- cooldown entre análises do mesmo contexto: `LLM_COOLDOWN_SEGUNDOS`;
- timeout: `LLM_TIMEOUT_SEGUNDOS` (padrão 30);
- retries: máx. 2 com backoff;
- resposta inválida: descartar, log WARNING, não bloquear engine.

### 6.2 — Separação de responsabilidades (normativa)

| Componente | Responsável por |
|------------|-----------------|
| Motor quantitativo | indicadores, estatística, risco, entradas/saídas, trailing, sizing, validações matemáticas |
| LLM (Ollama) | auditoria, interpretação contextual, sumarização, explicação, confirmação contextual, inconsistências |
| UI | visualização, confirmações humanas, alertas |
| Risk Manager | bloqueios, limites, drawdown |
| Brokers | execução paper/real |

**Regra absoluta:** o sistema **nunca** depende exclusivamente do LLM para operar.

### 6.3 — Proteção contra overfitting (normativa)

O sistema **não deve:**

- otimizar excessivamente para períodos específicos sem validação walk-forward;
- ajustar parâmetros com conhecimento futuro;
- usar dados futuros em backtests;
- assumir que padrões históricos permanecem válidos.

Backtest deve: respeitar ordem temporal, evitar lookahead, incluir slippage/taxa/delay/spread, walk-forward básico.

---

## 7. Arquitetura

### 7.1 — Visão em camadas

```
┌─────────────────────────────────────────────────────────────┐
│                    UI (React + Plotly)                       │
│         WebSocket cliente ←→ FastAPI (REST + WS)             │
└────────────────────────────┬────────────────────────────────┘
                             │
┌────────────────────────────▼────────────────────────────────┐
│              API / Orquestração (FastAPI + uvicorn)          │
│         expõe estado, métricas, confirmações manuais         │
└────────────────────────────┬────────────────────────────────┘
                             │ eventos / comandos
┌────────────────────────────▼────────────────────────────────┐
│                    Barramento de Eventos                     │
│                  (events/event_bus.py)                       │
└─┬──────────┬──────────┬──────────┬──────────┬──────────────┘
  │          │          │          │          │
  ▼          ▼          ▼          ▼          ▼
 Dados    Indic.   Estratégia   Risco    Trading
         + Sinais           + LLM audit
  │          │          │          │          │
  └──────────┴──────────┴──────────┴──────────┘
                             │
                    Persistência (SQLite)
                    Monitoramento / Watchdog
```

### 7.2 — Árvore de diretórios normativa

```
vyn-trader/
├── main.py                      # ponto de entrada; boot e orquestração
├── config/
│   ├── settings.py              # Pydantic Settings
│   └── env.example
├── data/
│   ├── binance_client.py        # REST assíncrono
│   ├── market_data_service.py   # agregação e janela 6h
│   └── websocket_manager.py     # streams kline + ticker
├── indicators/
│   ├── ema.py
│   ├── rsi.py
│   ├── vwap.py
│   ├── atr.py
│   ├── volume.py
│   └── support_resistance.py
├── strategy/
│   ├── multi_timeframe_strategy.py
│   ├── signal_engine.py
│   ├── entry_finder.py
│   └── exit_rules.py
├── risk/
│   ├── risk_manager.py
│   ├── position_sizer.py
│   ├── drawdown_guard.py
│   └── leverage_guard.py
├── trading/
│   ├── paper_broker.py
│   ├── real_broker.py
│   ├── order_manager.py
│   └── position_manager.py
├── llm/
│   ├── ollama_client.py
│   ├── llm_auditor.py
│   ├── prompt_manager.py
│   └── response_validator.py
├── events/
│   ├── event_bus.py
│   └── event_types.py
├── monitoring/
│   ├── metrics_service.py
│   ├── healthcheck.py
│   └── watchdog.py
├── ui/                          # backend serve API; frontend em ui/frontend/
│   ├── dashboard.py             # rotas FastAPI relacionadas à UI
│   └── ...
├── storage/
│   ├── database.py
│   ├── models.py
│   └── trade_repository.py
└── tests/
    ├── unit/
    ├── integration/
    └── backtest/
```

### 7.3 — Arquitetura orientada a eventos

**Barramento:** `EventBus` assíncrono pub/sub in-process (Fase 1). Cada evento é instância tipada de `event_types.py`.

**Catálogo mínimo de eventos:**

| Evento | Produtor típico | Consumidores típicos |
|--------|-----------------|----------------------|
| `novo_candle` | websocket_manager | indicators, strategy |
| `tendencia_alterada` | signal_engine | UI, llm_auditor |
| `sinal_detectado` | signal_engine | risk, llm, UI |
| `entrada_aprovada` | risk_manager | trading, UI |
| `entrada_rejeitada` | risk_manager | UI, logs |
| `posicao_aberta` | position_manager | UI, metrics |
| `posicao_fechada` | position_manager | storage, metrics |
| `stop_atingido` | exit_rules | trading, UI |
| `take_atingido` | exit_rules | trading, UI |
| `limite_risco_atingido` | drawdown_guard | state machine, UI |
| `websocket_desconectado` | websocket_manager | watchdog, state machine |
| `websocket_reconectado` | websocket_manager | market_data |
| `llm_resposta_valida` | response_validator | UI, logs |
| `llm_resposta_invalida` | response_validator | metrics, logs |
| `estado_alterado` | state machine | UI, logs |
| `alerta_risco` | risk_manager | UI |
| `heartbeat` | watchdog | monitoring |
| `dados_atrasados` | market_data_service | risk, state machine |
| `componente_critico_falhou` | healthcheck | state machine |

**Contrato do evento:**

```python
# Estrutura conceitual (implementação futura)
class EventoBase:
    tipo: str
    timestamp: datetime
    modulo_origem: str
    payload: dict
    correlacao_id: str | None
```

### 7.4 — Máquina de estados

**Estados:**

| Estado | Descrição |
|--------|-----------|
| `INICIALIZANDO` | Boot, carrega config, valida ambiente |
| `SINCRONIZANDO_DADOS` | Backfill REST + subscribe WS |
| `ANALISANDO` | Processando indicadores e sinais |
| `AGUARDANDO_ENTRADA` | Sem posição; monitorando gatilhos |
| `POSICAO_ABERTA` | Posição ativa; monitorando saídas |
| `BLOQUEADO_RISCO` | Novas entradas proibidas por risco |
| `ERRO` | Falha crítica; apenas monitoramento seguro |
| `RECONECTANDO` | WS/API reconectando |
| `PAPER_TRADING` | Modo simulação ativo (flag operacional) |
| `REAL_TRADING` | Modo real ativo (apenas com gates) |

**Nota:** `PAPER_TRADING` e `REAL_TRADING` são **modos** ortogonais ao estado operacional; o estado primário continua sendo um dos demais.

**Diagrama de transições (simplificado):**

```mermaid
stateDiagram-v2
    [*] --> INICIALIZANDO
    INICIALIZANDO --> SINCRONIZANDO_DADOS
    SINCRONIZANDO_DADOS --> ANALISANDO: dados_ok
    SINCRONIZANDO_DADOS --> RECONECTANDO: falha_ws
    RECONECTANDO --> SINCRONIZANDO_DADOS: reconectado
    ANALISANDO --> AGUARDANDO_ENTRADA: sem_posicao
    AGUARDANDO_ENTRADA --> POSICAO_ABERTA: entrada_aprovada
    POSICAO_ABERTA --> AGUARDANDO_ENTRADA: posicao_fechada
    AGUARDANDO_ENTRADA --> BLOQUEADO_RISCO: limite_risco
    POSICAO_ABERTA --> BLOQUEADO_RISCO: limite_risco
    BLOQUEADO_RISCO --> AGUARDANDO_ENTRADA: risco_normalizado
    ANALISANDO --> ERRO: falha_critica
    AGUARDANDO_ENTRADA --> ERRO: falha_critica
    POSICAO_ABERTA --> RECONECTANDO: ws_caiu
    ERRO --> SINCRONIZANDO_DADOS: recuperacao_manual
```

**Regras de transição:**

- Toda transição gera log `INFO` com `estado_anterior`, `estado_novo`, `motivo`.
- Em `ERRO`: bloquear novas entradas; manter monitoramento de posição aberta.
- Em `BLOQUEADO_RISCO`: permitir apenas fechamentos/reduções, nunca aumento.

### 7.5 — Módulos e interfaces (contratos internos)

#### `data/websocket_manager.py`

- Responsabilidade: manter conexões WS, reconexão, heartbeat.
- Interface: `iniciar()`, `parar()`, `inscrever_timeframe(tf)`, callback `on_kline`.
- SLA staleness: se último candle > `CANDLE_STALE_SEGUNDOS` → emitir `dados_atrasados`.

#### `strategy/signal_engine.py`

- Entrada: snapshots de indicadores multi-TF.
- Saída: objeto `Sinal` (modelo de dados).
- Sem efeitos colaterais (pure function + emissão de evento pelo orquestrador).

#### `risk/risk_manager.py`

- Método: `avaliar_entrada(sinal, estado_conta, mercado) -> ResultadoRisco`.
- Pode retornar: `APROVADO`, `REJEITADO`, `BLOQUEIO_TEMPORARIO`.

#### `trading/paper_broker.py`

- Interface idêntica a `real_broker.py` (padrão Strategy).
- Métodos: `abrir_posicao`, `fechar_posicao`, `atualizar_ordens`, `consultar_posicoes`.

#### `llm/llm_auditor.py`

- Método: `auditar_contexto(contexto: ContextoAuditoria) -> DecisaoLLM | None`.
- Nunca chama broker.

### 7.6 — Failsafe e recuperação

| Cenário | Comportamento obrigatório |
|---------|---------------------------|
| WS desconecta | `RECONECTANDO`, bloquear entradas, manter posições |
| LLM timeout | Ignorar auditoria, log WARNING |
| DB indisponível | Modo degradado memória; bloquear entradas se persistência obrigatória |
| Engine congelado | watchdog reinicia tarefa ou alerta CRITICAL |
| Resposta LLM inválida | Descartar; métrica `llm_respostas_invalidas++` |
| Crash processo | ao reiniciar, carregar posições abertas do SQLite |

---

## 8. Stack técnica

| Tecnologia | Versão mínima | Justificativa técnica |
|------------|---------------|------------------------|
| **Python** | 3.11+ | `asyncio` maduro, tipagem, performance adequada |
| **FastAPI** | 0.110+ | API local assíncrona, OpenAPI, WebSocket nativo |
| **uvicorn** | latest stable | ASGI server leve para dev e prod local |
| **React** | 18+ | UI reativa, ecossistema maduro para dashboard |
| **TypeScript** | 5+ | Tipagem no frontend, menos erros em contratos WS |
| **SQLite** | 3 | Zero-config, suficiente para Fase 1 local |
| **PostgreSQL** | opcional | Escala futura; mesma camada repositório |
| **python-binance** ou **ccxt** | avaliar na impl. | `python-binance` é específico e completo para Futures; ccxt abstrai mas adiciona latência — **preferência: python-binance** para WS nativo; ccxt como fallback documentado |
| **Polars** | 0.20+ | Mais rápido que Pandas para séries temporais grandes; API expressiva |
| **Pydantic** | v2 | Settings, validação LLM, modelos API |
| **Plotly** | 5+ | Gráficos financeiros interativos |
| **pytest** | 8+ | Testes unitários e integração |
| **asyncio** | stdlib | Concorrência I/O-bound |
| **Ollama** | local | LLM sem custo de API externa |
| **httpx** | async | Cliente HTTP async para Ollama |
| **structlog** ou **logging** std | logs estruturados JSON opcional |

**Decisões explícitas:**

- **Polars sobre Pandas:** menor footprint e velocidade em rolling windows; Pandas aceito apenas se bloqueante na impl.
- **FastAPI separado do engine:** permite reiniciar UI sem matar engine (futuro).
- **React sobre Streamlit/Dash:** maior controle de UX tempo real e componentes custom.
- **SQLite primeiro:** reduz complexidade operacional; contrato de repositório abstrai migração.

---

## 9. Fluxo de dados

### 9.1 — Fluxo principal (tempo real)

```
Binance WS (kline 1s/1m/5m/15m)
    → websocket_manager normaliza MarketCandle
    → event_bus: novo_candle
    → market_data_service atualiza buffers (6h)
    → indicators/* atualiza cache incremental
    → signal_engine avalia confluência
    → event_bus: sinal_detectado | tendencia_alterada
    → risk_manager avalia
    → [opcional] llm_auditor (se gatilho + throttle OK)
    → event_bus: entrada_aprovada | entrada_rejeitada
    → paper_broker | real_broker (se aprovado)
    → position_manager → storage
    → metrics_service
    → FastAPI WS → React dashboard
```

### 9.2 — Fluxo de backfill inicial

```
Boot → SINCRONIZANDO_DADOS
    → REST: buscar candles 6h × 4 timeframes
    → popular buffers
    → calcular indicadores iniciais (batch único permitido)
    → subscribe WS
    → transição ANALISANDO
```

### 9.3 — Fluxo LLM

```
Gatilho válido
    → montar ContextoAuditoria (JSON serializável, sem dados brutos excessivos)
    → prompt_manager monta prompt versão N
    → ollama_client.generate (timeout, retry)
    → response_validator (JSON + Pydantic DecisaoLLM)
    → se válido: enriquecer logs/UI
    → se inválido: llm_resposta_invalida, continuar
```

### 9.4 — Fluxo UI

```
React mount
    → REST GET /api/estado
    → WS /ws/eventos
    → recebe snapshots + deltas
    → atualiza cards, gráfico, tabelas, logs
```

---

## 10. Estratégia inicial

### 10.1 — Filosofia

Estratégia de **confluência multi-timeframe** com hierarquia: **15m define viés → 5m confirma estrutura → 1m dispara → 1s refina timing**. Nenhum timeframe inferior pode contradizer o 15m sem penalidade severa na confiança.

**Duração alvo do trade:** 5–15 minutos.

### 10.2 — Regras por timeframe

#### Timeframe 15m — Tendência principal

| Elemento | Regra |
|----------|-------|
| EMA 9 / 21 / 200 | Alinhamento bullish: EMA9 > EMA21 > EMA200; bearish inverso |
| VWAP | Preço acima VWAP favorece LONG; abaixo favorece SHORT |
| Estrutura | Higher highs/higher lows (LONG) ou lower lows (SHORT) nas últimas N barras |
| Saída | Viés: `ALTA`, `BAIXA`, `LATERAL` |

**Lateral 15m:** força confiança máxima ≤ 40; bloqueio de entrada se `BLOQUEAR_LATERAL=true`.

#### Timeframe 5m — Confirmação

| Elemento | Regra |
|----------|-------|
| Pullback | Retração até EMA21 ou zona S/R sem romper estrutura 15m |
| ATR | Volatilidade dentro de bandas [ATR_MIN, ATR_MAX]; fora → bloqueio |
| Confirmação | Candle de reversão ou continuação alinhado ao viés 15m |

#### Timeframe 1m — Gatilho

| Elemento | Regra |
|----------|-------|
| RSI | LONG: RSI sai de sobrevenda (<30) e cruza acima 40; SHORT simétrico |
| Volume | Volume relativo ≥ `VOLUME_MINIMO_RELATIVO` no rompimento |
| Rompimento | Fechamento 1m além de micro-range dos últimos M candles |

#### Timeframe 1s — Refinamento

| Elemento | Regra |
|----------|-------|
| Micro rompimento | Confirmação direção nos últimos X segundos |
| Spread | spread ≤ `SPREAD_MAXIMO_BPS` |
| Velocidade | Delta preço não excede `VELOCIDADE_PRECO_MAX` (evitar perseguir spike) |

### 10.3 — Cálculo de confiança (0–100)

Fórmula ponderada inicial (parâmetros em `.env`):

```
confianca = (
    peso_15m * score_15m +
    peso_5m  * score_5m +
    peso_1m  * score_1m +
    peso_1s  * score_1s
) - penalidade_conflito - penalidade_lateral
```

- `score_*` ∈ [0, 100] por checklist de condições atendidas.
- Entrada permitida apenas se `confianca >= CONFIANCA_MINIMA` (padrão 65).

### 10.4 — Determinação de entrada, stop e take

**Entrada sugerida:** preço de fechamento do candle 1m de gatilho ou limite configurável (offset em ticks).

**Stop loss (obrigatório):**

- LONG: abaixo do último swing low 5m ou `entrada - k_atr * ATR_5m` (k padrão 1.5).
- SHORT: acima do swing high 5m ou simétrico.

**Take profit (obrigatório):**

- Razão risco/retorno mínima `RR_MINIMO` (padrão 1.5).
- `take = entrada + RR * (entrada - stop)` para LONG.

**Rejeição automática:** se `RR < RR_MINIMO` → `entrada_rejeitada`.

### 10.5 — Regras de saída (`exit_rules.py`)

| Tipo | Condição |
|------|----------|
| Stop | Preço atinge stop |
| Take | Preço atinge take |
| Trailing | Opcional após `TRAILING_ATIVAR_EM_R` múltiplos de R |
| Break-even | Opcional mover stop para entrada após `BE_ATIVAR_EM_R` |
| Tempo | Fechar se duração > `DURACAO_MAX_TRADE_MIN` (padrão 15) |
| Invalidação | Viés 15m inverte → considerar saída antecipada |

### 10.6 — Formato de explicação do sinal (transparência)

Todo sinal deve incluir `motivo_detalhado`:

```json
{
  "direcao": "LONG",
  "confianca": 72,
  "fatores_positivos": [
    "15m: EMAs alinhadas alta",
    "5m: pullback respeitou EMA21",
    "1m: RSI cruzou 40 com volume 1.8x média"
  ],
  "fatores_negativos": [
    "1s: spread próximo do limite"
  ],
  "timeframes_confirmados": ["15m", "5m", "1m"],
  "timeframes_pendentes": ["1s"],
  "cenario_rejeitado": "SHORT ignorado: viés 15m alta"
}
```

---

## 11. Gestão de risco

### 11.1 — Parâmetros obrigatórios (defaults sugeridos)

| Parâmetro | Env | Default | Descrição |
|-----------|-----|---------|-----------|
| Risco por trade | `RISCO_MAX_POR_TRADE_PCT` | 0.5% | % equity em risco no stop |
| Perda máxima diária | `PERDA_MAX_DIARIA_PCT` | 2% | Drawdown diário → bloqueio |
| Cooldown entre trades | `COOLDOWN_ENTRE_TRADES_SEG` | 300 | Anti-overtrading |
| Limite trades/dia | `MAX_TRADES_DIA` | 10 | |
| RR mínimo | `RR_MINIMO` | 1.5 | |
| Confiança mínima | `CONFIANCA_MINIMA` | 65 | |
| Alavancagem máxima | `ALAVANCAGEM_MAX` | 5 | |
| Tamanho máx posição | `TAMANHO_MAX_POSICAO_USDT` | 1000 | |
| Spread máximo | `SPREAD_MAXIMO_BPS` | 5 | |
| Entradas seguidas | `MAX_ENTRADAS_SEGUIDAS` | 2 | Mesma direção sem pausa |

### 11.2 — Position sizing

```
risco_usdt = equity * RISCO_MAX_POR_TRADE_PCT
distancia_stop = abs(entrada - stop)
quantidade = risco_usdt / distancia_stop
quantidade = min(quantidade, TAMANHO_MAX_POSICAO_USDT / entrada)
```

Aplicar `leverage_guard` antes de enviar ordem.

### 11.3 — Condições de bloqueio (checklist normativo)

O `risk_manager` deve rejeitar entrada se **qualquer** item for verdadeiro:

1. `drawdown_diario >= PERDA_MAX_DIARIA_PCT`
2. `spread_atual > SPREAD_MAXIMO_BPS`
3. `volatilidade_atr > ATR_MAXIMO` ou `< ATR_MINIMO`
4. `atraso_ultimo_candle > CANDLE_STALE_SEGUNDOS`
5. `websocket_instavel` (N desconexões em M minutos)
6. `posicao_aberta_mesma_direcao`
7. `rr_calculado < RR_MINIMO`
8. `confianca < CONFIANCA_MINIMA`
9. `mercado_lateral_15m && BLOQUEAR_LATERAL`
10. `trades_hoje >= MAX_TRADES_DIA`
11. `tempo_desde_ultimo_trade < COOLDOWN_ENTRE_TRADES_SEG`
12. `entradas_seguidas >= MAX_ENTRADAS_SEGUIDAS`
13. `estado_maquina in (BLOQUEADO_RISCO, ERRO, RECONECTANDO)`
14. `llm_auditoria_obrigatoria && llm_indisponivel` (se configurado)
15. `revenge_trading_detectado` (perda recente + tentativa mesma direção < T seg)

### 11.4 — Drawdown guard

- Calcular PnL realizado + não realizado do dia.
- Ao atingir limite → `limite_risco_atingido` → estado `BLOQUEADO_RISCO`.
- Desbloqueio apenas: novo dia UTC ou reset manual com confirmação dupla na UI.

### 11.5 — Revenge trading

Definição: tentativa de entrada na mesma direção dentro de `REVENGE_COOLDOWN_SEG` (padrão 600) após stop loss.

Ação: rejeitar + log WARNING + alerta UI.

---

## 12. Paper trading

### 12.1 — Requisitos funcionais

- Simular ordens market e limit.
- Aplicar:
  - **slippage:** `PAPER_SLIPPAGE_BPS` (padrão 2 bps);
  - **taxa:** `PAPER_TAXA_TAKER` / `PAPER_TAXA_MAKER` (defaults Binance Futures);
  - **spread:** metade do spread bid-ask simulado;
  - **delay:** `PAPER_DELAY_MS` (padrão 50–200 ms aleatório uniforme);
  - **execução parcial:** opcional se liquidez simulada insuficiente (`PAPER_EXECUCAO_PARCIAL=true`).
- PnL líquido = bruto - taxas - slippage.
- Persistir cada fill em `Trade` / `Position`.

### 12.2 — Sincronização com mercado

- Preço de marcação: último trade ou mark price do stream.
- Stops/takes avaliados a cada tick ou candle 1s (configurável).

### 12.3 — Equity simulada

- `PAPER_SALDO_INICIAL_USDT` (padrão 10000).
- Atualizar equity após cada trade fechado.

### 12.4 — Diferença para real trading

| Aspecto | Paper | Real |
|---------|-------|------|
| API ordens | Simulado internamente | Binance REST assinado |
| Slippage | Modelo paramétrico | Mercado real |
| Risco | Sem perda real | Perda real |

---

## 13. Interface gráfica

### 13.1 — Stack UI

- **Frontend:** React + TypeScript + Vite.
- **Gráficos:** Plotly.js ou react-plotly.js.
- **Estilo:** CSS modules ou Tailwind (decisão na impl.; manter consistência).
- **Comunicação:** REST + WebSocket (`/ws/eventos`).

### 13.2 — Layout obrigatório

#### 1. Card de status geral

| Campo | Fonte |
|-------|-------|
| Conexão Binance | healthcheck |
| Modo paper/real | settings |
| Símbolo | BTCUSDT |
| Preço atual | ticker WS |
| Latência WS | metrics |
| Status robô | máquina de estados |

#### 2. Painel de tendência

Para cada TF (1s, 1m, 5m, 15m):

- direção: `ALTA` | `BAIXA` | `LATERAL`;
- força: 0–100;
- ícones/cores semânticos (verde/vermelho/cinza).

#### 3. Painel de sinal

- direção: LONG | SHORT | NEUTRO;
- entrada, stop, take;
- risco/retorno;
- confiança (%);
- motivo (texto expandível + JSON).

#### 4. Gráfico principal

- candles (TF selecionável, default 1m);
- EMAs 9/21/200;
- VWAP;
- zonas S/R;
- marcadores entrada/stop/take;
- posição aberta destacada.

#### 5. Tabela posições abertas

Colunas: direção, tamanho, entrada, mark, PnL não realizado, stop, take, duração.

#### 6. Histórico de trades

Filtros: data, direção, resultado.

#### 7. Logs de decisão

Stream tempo real; filtros por nível e módulo.

#### 8. Alertas

Banner/toast para: risco, desconexão, LLM offline, bloqueio drawdown.

### 13.3 — Painéis de observabilidade

- Status Ollama (online/offline, modelo, última latência).
- Status Binance.
- Uso LLM (chamadas/hora, última chamada).
- Bloqueios ativos do risk manager (lista de flags).

### 13.4 — Confirmação real trading (UI)

Tela modal com checklist:

- [ ] Entendi que posso perder capital
- [ ] Executei paper por ≥ N dias
- [ ] Confirmo `ENABLE_REAL_TRADING=true` no .env
- [ ] Digitar frase de confirmação: `CONFIRMO_TRADING_REAL`

Sem todos marcados → botão desabilitado.

### 13.5 — Idioma

**Toda** string visível ao usuário em português.

---

## 14. Modelo de dados

Todos os modelos implementados com **Pydantic v2** em `storage/models.py` (e espelhados na API).

### 14.1 — MarketCandle

```python
class MarketCandle(BaseModel):
    simbolo: str                    # "BTCUSDT"
    timeframe: str                  # "1s" | "1m" | "5m" | "15m"
    abertura_ts: datetime
    fechamento_ts: datetime
    abertura: Decimal
    maxima: Decimal
    minima: Decimal
    fechamento: Decimal
    volume: Decimal
    volume_quote: Decimal | None
    fechado: bool                   # candle fechado vs parcial
    fonte: str                      # "websocket" | "rest"
```

### 14.2 — Sinal

```python
class Sinal(BaseModel):
    id: str
    criado_em: datetime
    direcao: Literal["LONG", "SHORT", "NEUTRO"]
    confianca: float                # 0-100
    entrada_sugerida: Decimal | None
    stop_loss: Decimal | None
    take_profit: Decimal | None
    risco_retorno: float | None
    motivo_detalhado: dict
    indicadores_snapshot: dict
    expirado_em: datetime | None
```

### 14.3 — Position

```python
class Position(BaseModel):
    id: str
    simbolo: str
    direcao: Literal["LONG", "SHORT"]
    tamanho: Decimal
    preco_entrada: Decimal
    stop_loss: Decimal
    take_profit: Decimal
    alavancagem: int
    aberta_em: datetime
    modo: Literal["PAPER", "REAL"]
    pnl_nao_realizado: Decimal
    status: Literal["ABERTA", "FECHANDO", "FECHADA"]
```

### 14.4 — Trade

```python
class Trade(BaseModel):
    id: str
    posicao_id: str
    lado: Literal["COMPRA", "VENDA"]
    preco: Decimal
    quantidade: Decimal
    taxa: Decimal
    slippage: Decimal
    executado_em: datetime
    tipo: Literal["ENTRADA", "SAIDA", "STOP", "TAKE", "MANUAL"]
    pnl_realizado: Decimal | None
```

### 14.5 — RiskEvent

```python
class RiskEvent(BaseModel):
    id: str
    criado_em: datetime
    tipo: str                       # ex: "DRAWDOWN", "SPREAD_ALTO"
    severidade: Literal["INFO", "WARNING", "CRITICAL"]
    mensagem: str
    contexto: dict
    bloqueio_ativo: bool
```

### 14.6 — LLMDecision

```python
class LLMDecision(BaseModel):
    id: str
    criado_em: datetime
    modelo: str
    prompt_versao: str
    entrada_contexto_hash: str
    parecer: Literal["CONCORDA", "DISCORDA", "NEUTRO", "INCONCLUSIVO"]
    confianca_ajustada: float | None
    explicacao: str
    inconsistencias: list[str]
    tempo_inferencia_ms: int
    valido: bool
```

**Schema JSON esperado do LLM (validação):**

```json
{
  "parecer": "CONCORDA",
  "confianca_ajustada": 68,
  "explicacao": "Texto em português...",
  "inconsistencias": [],
  "fatores_contextuais": ["notícia macro não modelada"]
}
```

### 14.7 — SystemEvent

```python
class SystemEvent(BaseModel):
    id: str
    criado_em: datetime
    tipo: str
    modulo: str
    nivel: str
    mensagem: str
    payload: dict
```

### 14.8 — Persistência SQLite (tabelas)

- `candles` (opcional, apenas se `PERSISTIR_CANDLES=true`)
- `sinais`
- `posicoes`
- `trades`
- `eventos_risco`
- `decisoes_llm`
- `eventos_sistema`
- `estado_aplicacao` (snapshot máquina estados)

---

## 15. Configurações

Arquivo `.env` (nunca commitar; usar `config/env.example`).

### 15.1 — Binance

```env
BINANCE_API_KEY=
BINANCE_API_SECRET=
BINANCE_TESTNET=false
SIMBOLO=BTCUSDT
```

### 15.2 — Modo operação e segurança

```env
ENABLE_REAL_TRADING=false
MODO_PADRAO=PAPER
CONFIRMACAO_REAL_TRADING=false
FRASE_CONFIRMACAO_REAL=CONFIRMO_TRADING_REAL
PAPER_SALDO_INICIAL_USDT=10000
```

### 15.3 — Ollama / LLM

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen3:8b
USE_LLM_AUDITOR=true
LLM_TEMPERATURA=0.2
LLM_TIMEOUT_SEGUNDOS=30
LLM_MAX_RETRIES=2
LLM_DEBOUNCE_SEGUNDOS=30
LLM_COOLDOWN_SEGUNDOS=120
LLM_MAX_CHAMADAS_HORA=20
LLM_MAX_TOKENS_CONTEXTO=4096
LLM_AUDITORIA_OBRIGATORIA=false
```

### 15.4 — Risco

```env
RISCO_MAX_POR_TRADE_PCT=0.5
PERDA_MAX_DIARIA_PCT=2
COOLDOWN_ENTRE_TRADES_SEG=300
MAX_TRADES_DIA=10
RR_MINIMO=1.5
CONFIANCA_MINIMA=65
ALAVANCAGEM_MAX=5
TAMANHO_MAX_POSICAO_USDT=1000
SPREAD_MAXIMO_BPS=5
MAX_ENTRADAS_SEGUIDAS=2
BLOQUEAR_LATERAL=true
REVENGE_COOLDOWN_SEG=600
```

### 15.5 — Timeframes e dados

```env
TIMEFRAMES=1s,1m,5m,15m
JANELA_ANALISE_HORAS=6
CANDLE_STALE_SEGUNDOS=10
ATR_MINIMO=0
ATR_MAXIMO=999999
VOLUME_MINIMO_RELATIVO=1.2
```

### 15.6 — Paper trading

```env
PAPER_SLIPPAGE_BPS=2
PAPER_TAXA_TAKER=0.0004
PAPER_TAXA_MAKER=0.0002
PAPER_DELAY_MS=100
PAPER_EXECUCAO_PARCIAL=false
```

### 15.7 — Logging

```env
LOG_NIVEL=INFO
LOG_ARQUIVO=logs/vyn-trader.log
LOG_ROTACAO_MB=50
LOG_BACKUP_COUNT=10
LOG_FORMATO_JSON=false
```

### 15.8 — API / UI

```env
API_HOST=127.0.0.1
API_PORT=8000
UI_URL=http://localhost:5173
```

### 15.9 — Métricas

```env
METRICAS_INTERVALO_SEG=5
WATCHDOG_INTERVALO_SEG=10
```

### 15.10 — Pesos estratégia

```env
PESO_15M=0.35
PESO_5M=0.30
PESO_1M=0.25
PESO_1S=0.10
```

**Carregamento:** `config/settings.py` via `pydantic-settings`; validação no boot; falha de validação → estado `ERRO` com log CRITICAL.

---

## 16. Segurança

### 16.1 — Regras absolutas

1. Sistema **inicia obrigatoriamente** em PAPER TRADING.
2. Execução real **desativada por padrão** (`ENABLE_REAL_TRADING=false`).
3. Variável `ENABLE_REAL_TRADING` documentada e verificada no boot.
4. Mesmo com `ENABLE_REAL_TRADING=true`, exige **todas** as condições:

| # | Condição |
|---|----------|
| 1 | API key e secret válidas (teste assinatura) |
| 2 | `CONFIRMACAO_REAL_TRADING=true` no .env |
| 3 | Confirmação explícita no dashboard (modal) |
| 4 | Frase de confirmação digitada corretamente |
| 5 | `PERDA_MAX_DIARIA_PCT` configurado |
| 6 | `ALAVANCAGEM_MAX` configurado |
| 7 | `TAMANHO_MAX_POSICAO_USDT` configurado |
| 8 | Proteção contra múltiplas entradas seguidas ativa |
| 9 | Paper executado por período mínimo (`PAPER_MIN_DIAS=7`) — warning se não |
| 10 | Validação de saldo suficiente |
| 11 | Limite máximo absoluto de perda (`PERDA_ABSOLUTA_MAX_USDT`) |
| 12 | Limite máximo ordens simultâneas (`MAX_ORDENS_SIMULTANEAS=1`) |
| 13 | Bloqueio revenge trading ativo |

### 16.2 — Proteção de segredos

- `.env` no `.gitignore`.
- Nunca logar API secret.
- Mascarar chaves em logs (`****abcd`).

### 16.3 — Código

- `real_broker.py` deve conter guard clause no topo:

```python
# Conceitual — implementação futura
if not settings.enable_real_trading:
    raise ExecucaoRealDesabilitadaError(...)
```

- Dupla verificação em `order_manager` antes de enviar ordem.

### 16.4 — LLM

- LLM **nunca** recebe chaves API.
- LLM **nunca** retorna comando de ordem executável; apenas parecer auditor.

### 16.5 — Fail-safe componente crítico

Falha em: websocket, DB, engine, risk → bloquear novas entradas; monitorar posições; alertas CRITICAL.

---

## 17. Logs e auditoria

### 17.1 — Requisitos

- Extremamente detalhados em eventos de trading e risco.
- Estruturados quando `LOG_FORMATO_JSON=true`.
- Rotação por tamanho.
- Canais separados opcionais: `trades.log`, `risco.log`, `llm.log`, `conectividade.log`.

### 17.2 — Campos obrigatórios

| Campo | Descrição |
|-------|-----------|
| `timestamp` | ISO8601 UTC |
| `nivel` | DEBUG, INFO, WARNING, ERROR, CRITICAL |
| `modulo` | ex: `risk.risk_manager` |
| `evento` | ex: `entrada_rejeitada` |
| `contexto` | dict serializável |
| `decisao` | APROVADO / REJEITADO / etc. |
| `motivo` | Texto humano em português |
| `correlacao_id` | Rastreio request/trade |

### 17.3 — Exemplo de log de decisão

```json
{
  "timestamp": "2026-05-18T14:32:01.123Z",
  "nivel": "INFO",
  "modulo": "strategy.signal_engine",
  "evento": "sinal_detectado",
  "decisao": "LONG",
  "motivo": "Confluência 15m/5m/1m bullish; confiança 72",
  "contexto": {
    "confianca": 72,
    "rr": 1.8,
    "entrada": 61234.5
  }
}
```

### 17.4 — Requisitos de comentários no código (implementação)

Toda função importante deve documentar:

1. Propósito.
2. Lógica de trading (se aplicável).
3. Regras de risco.
4. Entradas/saídas.
5. Cálculos não triviais.
6. Proteções de segurança.

Formato: docstring em português + comentários inline onde a regra de negócio não for óbvia.

### 17.5 — Auditoria

- Logs de LLM armazenam hash do contexto, não prompt completo se contiver dados sensíveis.
- Retenção mínima: 30 dias (configurável).

---

## 18. Backtest

### 18.1 — Objetivo

Validar estratégia em dados históricos sem garantir performance futura.

### 18.2 — Requisitos

| Requisito | Implementação |
|-----------|---------------|
| Ordem temporal | Processar candles em sequência |
| Sem lookahead | Indicadores só usam dados até t atual |
| Slippage | Modelo paramétrico |
| Taxa | Taker/maker configurável |
| Delay | Simular latência ordem |
| Spread | Modelo fixo ou histórico se disponível |
| Walk-forward | Janela treino N, teste M, deslocar |

### 18.3 — Métricas de saída

- total trades, winrate, profit factor;
- max drawdown;
- sharpe simplificado (opcional);
- expectancy;
- tempo médio em trade;
- distribuição por hora do dia.

### 18.4 — Localização

`tests/backtest/` + CLI `python -m tests.backtest.runner --de 2025-01-01 --ate 2025-06-01`.

### 18.5 — Dados

- Fonte: arquivos CSV exportados ou download REST histórico.
- Não misturar granularidades incorretamente.

---

## 19. Testes

### 19.1 — Pirâmide

| Camada | Escopo |
|--------|--------|
| Unitário | indicators, risk, signal_engine, validators |
| Integração | websocket mock, paper broker, API |
| Backtest | estratégia completa em dataset fixo |

### 19.2 — Cobertura mínima (módulos críticos)

- `risk_manager.py` ≥ 90%
- `signal_engine.py` ≥ 85%
- `drawdown_guard.py` ≥ 90%
- `response_validator.py` ≥ 95%
- `paper_broker.py` ≥ 85%

### 19.3 — Casos de teste obrigatórios

1. Boot sempre inicia em paper.
2. `ENABLE_REAL_TRADING=false` impede ordem real.
3. Entrada sem stop rejeitada.
4. Drawdown bloqueia entradas.
5. LLM JSON inválido não quebra engine.
6. Stale candle bloqueia entrada.
7. Revenge trading bloqueado.
8. Transições de estado logadas.

### 19.4 — Ferramentas

- pytest + pytest-asyncio
- httpx mock / respx
- fixtures em `tests/fixtures/candles/`

---

## 20. Roadmap

### Fase 1 — MVP (contrato atual)

- Paper trading completo
- Dashboard local
- Estratégia confluência MTF
- Ollama auditor opcional
- SQLite
- Backtest básico

### Fase 2 — Robustez

- PostgreSQL
- Testes integração WS reais (testnet)
- Melhorias UI (múltiplos layouts)

### Fase 3 — Real trading controlado

- Testnet Binance
- Checklist real reforçado
- Auditoria externa de logs

### Fase 4 — Pesquisa (opcional)

- Walk-forward automatizado
- Mais indicadores
- Segundo par (ETHUSDT) — somente após estabilidade BTC

**Explicitamente fora do roadmap imediato:** ML preditivo, otimização genética, trading autônomo sem supervisão.

---

## 21. Critérios de aceite

| # | Critério | Verificação |
|---|----------|-------------|
| 1 | Sistema inicia em paper trading | `MODO_PADRAO=PAPER`, UI exibe "Simulação" |
| 2 | Dashboard abre localmente | `UI_URL` acessível |
| 3 | Binance atualiza em tempo real | Preço muda; latência < 2s |
| 4 | Tendências corretas por TF | Comparar manualmente com exchange |
| 5 | LONG/SHORT/NEUTRO gerados | Logs + painel sinal |
| 6 | Nenhum trade sem stop/take | Teste unitário + inspeção |
| 7 | Nenhuma ordem real por padrão | `ENABLE_REAL_TRADING=false` |
| 8 | Posições simuladas funcionam | Abrir/fechar paper |
| 9 | PnL tempo real | Atualização WS < 1s |
| 10 | Logs explicam decisões | Campos motivo preenchidos |
| 11 | Backtest executa | CLI retorna métricas |
| 12 | Testes unitários críticos passam | `pytest` green |

---

## 22. Limitações conhecidas

1. **Candle 1s na Binance:** verificar disponibilidade real do stream; pode exigir agregação local a partir de trades se kline 1s não existir — implementação deve documentar fallback para ticks/trades.
2. **Latência local:** não competir com HFT; delays de rede afetam execução real.
3. **LLM local:** qualidade variável por modelo; pode gerar falsos positivos/negativos — nunca decisório isolado.
4. **SQLite:** concorrência de escrita limitada; suficiente para single-user.
5. **Estratégia inicial:** heurística, não prova estatística de edge.
6. **Regime de mercado:** performance degrada em chop extremo mesmo com bloqueios.
7. **Manutenção Binance:** mudanças de API podem quebrar integração.
8. **GPU:** métrica opcional; Ollama pode usar CPU apenas.

---

## 23. Aviso de risco financeiro

**LEIA COM ATENÇÃO**

Este software é uma ferramenta de **estudo e simulação**. Trading de futuros de criptomoedas envolve **alto risco** de perda total do capital alocado.

- O sistema **não garante** lucros nem performance futura.
- Sinais são **probabilísticos** e podem estar errados.
- Resultados em paper trading **não reproduzem** necessariamente resultados reais.
- O autor do software e os desenvolvedores **não se responsabilizam** por perdas financeiras.
- Habilitar trading real é decisão **exclusiva e consciente** do usuário.
- Recomenda-se supervisão humana contínua e uso apenas de capital que o usuário pode perder integralmente.
- Consulte regulamentação local e termos da Binance antes de operar.

**Ao utilizar este software, o usuário declara compreender e aceitar estes riscos.**

---

## Apêndice A — Glossário

| Termo | Definição |
|-------|-----------|
| Paper trading | Simulação sem ordens reais na exchange |
| Confluência | Alinhamento de múltiplos fatores/timeframes |
| Drawdown | Queda do equity em relação ao pico |
| RR | Razão risco/retorno (reward/risk) |
| Viés | Direção predominante esperada |
| Staleness | Dados desatualizados |

## Apêndice B — Referências de implementação

- [Binance Futures API](https://binance-docs.github.io/apidocs/futures/en/)
- [Ollama API](https://github.com/ollama/ollama/blob/main/docs/api.md)
- Documentação FastAPI WebSocket
- Polars rolling functions

## Apêndice C — Controle de versão do contrato

| Versão | Data | Alteração |
|--------|------|-----------|
| 1.0.0 | 2026-05-18 | Versão inicial completa |

---

**FIM DO CONTRATO DE SOFTWARE**

*Próximo passo autorizado após aprovação deste documento: implementação modular conforme seções 7 e 8, respeitando todas as normas de segurança, idioma português e proibição de execução real sem gates.*
