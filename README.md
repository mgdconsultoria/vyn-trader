# Vyn Trader

Aplicação de **análise e operação assistida** em **BTCUSDT USD-M Futures** (Binance), com foco em preservação de capital, transparência das decisões e paper trading por padrão.

> **Aviso de risco:** Este software é para estudo e simulação. Trading de futuros envolve alto risco de perda. O sistema **não garante lucros**. Sinais são probabilísticos.

## Funcionalidades

- Conexão Binance Futures (REST + WebSocket)
- Candles multi-timeframe: 1s, 1m, 5m, 15m (janela 6h)
- Indicadores: EMA, RSI, VWAP, ATR, volume, suporte/resistência
- Estratégia de confluência multi-timeframe
- Gerenciamento de risco com bloqueios automáticos
- Paper trading com slippage, taxas e delay
- Dashboard React em tempo real
- Auditor LLM local via [Ollama](https://ollama.com) (opcional)
- Backtest histórico
- Logs detalhados de decisões

## Requisitos

- Python 3.11+
- Node.js 18+
- (Opcional) Ollama para auditoria contextual

## Instalação rápida

```bash
# Clone o repositório
git clone https://github.com/vynlabs/vyn-trader.git
cd vyn-trader

# Backend
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp config/env.example .env
mkdir -p logs data

# Frontend
cd frontend && npm install && cd ..
```

## Como utilizar

### 1. Iniciar o backend (motor + API)

Na raiz do projeto, com o venv ativo:

```bash
python main.py
```

- API: http://127.0.0.1:8000  
- Documentação OpenAPI: http://127.0.0.1:8000/docs  

O sistema inicia em **PAPER TRADING** (`ENABLE_REAL_TRADING=false` por padrão).

### 2. Iniciar o dashboard

Em outro terminal:

```bash
cd frontend
npm run dev
```

Abra http://localhost:5173

### 3. Ollama (opcional)

```bash
ollama pull qwen3:8b
ollama serve
```

No `.env`:

```env
USE_LLM_AUDITOR=true
OLLAMA_MODEL=qwen3:8b
OLLAMA_BASE_URL=http://localhost:11434
```

Se o Ollama estiver offline, o sistema **continua operando** sem auditoria LLM.

### 4. Verificar funcionamento

| Verificação | Esperado |
|-------------|----------|
| Modo | `PAPER` no dashboard |
| Binance | Status verde |
| Preço | Atualizando em tempo real |
| Sinal | LONG / SHORT / NEUTRO com motivo |
| Ordens reais | Nenhuma (sem API keys ou com trading desabilitado) |

## Configuração

Copie e edite o arquivo de ambiente:

```bash
cp config/env.example .env
```

Variáveis críticas de segurança:

```env
ENABLE_REAL_TRADING=false      # NUNCA true sem entender os riscos
MODO_PADRAO=PAPER
CONFIRMACAO_REAL_TRADING=false
```

Parâmetros de risco (exemplos):

```env
RISCO_MAX_POR_TRADE_PCT=0.5
PERDA_MAX_DIARIA_PCT=2
RR_MINIMO=1.5
CONFIANCA_MINIMA=65
MAX_TRADES_DIA=10
```

Lista completa em [`config/env.example`](config/env.example).

## Trading real (avançado)

**Não recomendado para iniciantes.** Exige:

1. `ENABLE_REAL_TRADING=true`
2. `CONFIRMACAO_REAL_TRADING=true`
3. `BINANCE_API_KEY` e `BINANCE_API_SECRET` válidas
4. Todos os limites de risco configurados
5. Paper trading prévio (mínimo 7 dias recomendado)

Mesmo assim, o módulo `real_broker.py` valida as gates antes de cada ordem.

## Testes

```bash
pytest
```

Backtest com dados sintéticos ou CSV:

```bash
python -m tests.backtest.runner
python -m tests.backtest.runner --csv caminho/para/candles.csv
```

Formato CSV: `timestamp,open,high,low,close,volume`

## Estrutura do projeto

```
vyn-trader/
├── main.py                 # Entrada
├── config/                 # Settings e .env
├── data/                   # Binance REST/WS
├── indicators/             # Indicadores técnicos
├── strategy/               # Sinais e confluência
├── risk/                   # Gerenciamento de risco
├── trading/                # Paper / real brokers
├── llm/                    # Ollama auditor
├── events/                 # Barramento de eventos
├── motor/                  # Orquestração
├── monitoring/             # Métricas e watchdog
├── api/                    # FastAPI
├── storage/                # SQLite
├── frontend/               # React dashboard
├── tests/                  # pytest + backtest
└── docs/                   # GitHub Pages
```

Especificação completa: [`SOFTWARE_CONTRACT.md`](SOFTWARE_CONTRACT.md)

## Documentação (GitHub Pages)

A documentação está em [`docs/`](docs/).

### Publicar no GitHub Pages

1. No GitHub: **Settings → Pages**
2. Source: **Deploy from a branch**
3. Branch: `main` (ou `master`), pasta **`/docs`**
4. Salvar — o site ficará em `https://<usuario>.github.io/vyn-trader/`

Ajuste `baseurl` em `docs/_config.yml` se o nome do repositório for diferente.

## API

| Endpoint | Descrição |
|----------|-----------|
| `GET /api/estado` | Estado completo |
| `GET /api/metricas` | Métricas internas |
| `GET /api/trades` | Histórico |
| `GET /api/health` | Saúde Binance/Ollama |
| `WS /ws/eventos` | Atualizações em tempo real |

## Segurança

- Inicia **sempre** em paper trading
- `ENABLE_REAL_TRADING=false` por padrão
- LLM **nunca** executa ordens
- Stop e take **obrigatórios**
- Bloqueio por drawdown, spread, cooldown, revenge trading

## Licença

Use por sua conta e risco. Consulte o aviso em `SOFTWARE_CONTRACT.md` seção 23.

## Contribuindo

1. Leia o `SOFTWARE_CONTRACT.md`
2. Mantenha código e logs em **português**
3. Não habilite trading real em PRs de exemplo
