---
layout: default
title: Instalação
---

# Instalação

## Requisitos

- Python 3.11+
- Node.js 18+
- Git
- (Opcional) [Ollama](https://ollama.com) para auditoria LLM

## Passo a passo

```bash
git clone https://github.com/vynlabs/vyn-trader.git
cd vyn-trader

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp config/env.example .env
# Edite .env se necessário

mkdir -p logs data
```

### Backend

```bash
python main.py
```

API em `http://127.0.0.1:8000`

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Dashboard em `http://localhost:5173`

### Ollama (opcional)

```bash
ollama pull qwen3:8b
ollama serve
```

Configure no `.env`:

```env
USE_LLM_AUDITOR=true
OLLAMA_MODEL=qwen3:8b
```

## Testes

```bash
pytest
python -m tests.backtest.runner
```
