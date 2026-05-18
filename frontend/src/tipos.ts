export interface EstadoApp {
  estado: string;
  modo: string;
  simbolo: string;
  preco_atual: string;
  equity: number;
  enable_real_trading: boolean;
  sinal: Sinal | null;
  mercado: Mercado;
  posicoes: Posicao[];
  metricas: Metricas;
  bloqueios_risco: string[];
  logs_decisao: LogDecisao[];
  alertas: Alerta[];
  ultima_analise: string | null;
  llm: LLMStatus;
  saude?: { binance: boolean; ollama: boolean };
}

export interface Sinal {
  direcao: string;
  confianca: number;
  entrada_sugerida?: string;
  stop_loss?: string;
  take_profit?: string;
  risco_retorno?: number;
  motivo_detalhado: {
    fatores_positivos?: string[];
    fatores_negativos?: string[];
    cenario_rejeitado?: string;
  };
}

export interface Mercado {
  tendencias: Record<string, { direcao: string; forca: number }>;
  candles_1m: { ts: string; o: number; h: number; l: number; c: number; v: number }[];
}

export interface Posicao {
  id: string;
  direcao: string;
  tamanho: string;
  preco_entrada: string;
  pnl_nao_realizado: string;
}

export interface Metricas {
  candles_processados: number;
  sinais_gerados: number;
  sinais_rejeitados: number;
  winrate_pct: number;
  uptime_segundos: number;
}

export interface LogDecisao {
  timestamp: string;
  evento: string;
  decisao: string;
  motivo: string;
}

export interface Alerta {
  severidade: string;
  mensagem: string;
}

export interface LLMStatus {
  online: boolean;
  modelo: string;
}
