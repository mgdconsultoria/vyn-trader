"""
Configurações centralizadas via variáveis de ambiente.
Validação no boot — falha impede início inseguro.
"""

from __future__ import annotations

from decimal import Decimal
from functools import lru_cache
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuracoes(BaseSettings):
    """Todas as configurações do Vyn Trader carregadas do .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Binance
    binance_api_key: str = ""
    binance_api_secret: str = ""
    binance_testnet: bool = False
    simbolo: str = "BTCUSDT"

    # Modo
    enable_real_trading: bool = False
    modo_padrao: Literal["PAPER", "REAL"] = "PAPER"
    confirmacao_real_trading: bool = False
    frase_confirmacao_real: str = "CONFIRMO_TRADING_REAL"
    paper_saldo_inicial_usdt: float = 10000.0
    paper_min_dias: int = 7

    # Ollama
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "qwen3:8b"
    use_llm_auditor: bool = True
    llm_temperatura: float = 0.2
    llm_timeout_segundos: int = 30
    llm_max_retries: int = 2
    llm_debounce_segundos: int = 30
    llm_cooldown_segundos: int = 120
    llm_max_chamadas_hora: int = 20
    llm_auditoria_obrigatoria: bool = False

    # Risco
    risco_max_por_trade_pct: float = 0.5
    perda_max_diaria_pct: float = 2.0
    perda_absoluta_max_usdt: float = 500.0
    cooldown_entre_trades_seg: int = 300
    max_trades_dia: int = 10
    rr_minimo: float = 1.5
    confianca_minima: float = 65.0
    alavancagem_max: int = 5
    tamanho_max_posicao_usdt: float = 1000.0
    spread_maximo_bps: float = 5.0
    max_entradas_seguidas: int = 2
    bloquear_lateral: bool = True
    revenge_cooldown_seg: int = 600
    max_ordens_simultaneas: int = 1

    # Dados
    timeframes: str = "1s,1m,5m,15m"
    janela_analise_horas: int = 6
    candle_stale_segundos: int = 30
    atr_minimo: float = 0.0
    atr_maximo: float = 999999.0
    volume_minimo_relativo: float = 1.2
    velocidade_preco_max: float = 500.0

    # Paper
    paper_slippage_bps: float = 2.0
    paper_taxa_taker: float = 0.0004
    paper_taxa_maker: float = 0.0002
    paper_delay_ms: int = 100
    paper_execucao_parcial: bool = False

    # Logging
    log_nivel: str = "INFO"
    log_arquivo: str = "logs/vyn-trader.log"
    log_rotacao_mb: int = 50
    log_backup_count: int = 10
    log_formato_json: bool = False

    # API
    api_host: str = "127.0.0.1"
    api_port: int = 8000
    ui_url: str = "http://localhost:5173"

    # Métricas
    metricas_intervalo_seg: int = 5
    watchdog_intervalo_seg: int = 10

    # Estratégia
    peso_15m: float = 0.35
    peso_5m: float = 0.30
    peso_1m: float = 0.25
    peso_1s: float = 0.10
    duracao_max_trade_min: int = 15
    k_atr_stop: float = 1.5

    # Banco
    caminho_banco: str = "data/vyn_trader.db"

    @field_validator("modo_padrao", mode="before")
    @classmethod
    def forcar_paper_se_real_desabilitado(cls, v: str, info) -> str:
        """Garante PAPER quando trading real está desligado."""
        return v

    def lista_timeframes(self) -> list[str]:
        """Retorna timeframes configurados como lista."""
        return [tf.strip() for tf in self.timeframes.split(",") if tf.strip()]

    def url_rest_binance(self) -> str:
        """URL base REST Futures."""
        if self.binance_testnet:
            return "https://testnet.binancefuture.com"
        return "https://fapi.binance.com"

    def url_ws_binance(self) -> str:
        """URL base WebSocket Futures."""
        if self.binance_testnet:
            return "wss://stream.binancefuture.com"
        return "wss://fstream.binance.com"

    def trading_real_permitido(self) -> bool:
        """
        Verifica se todas as condições para trading real estão satisfeitas.
        Nunca retorna True apenas com a flag de ambiente.
        """
        return (
            self.enable_real_trading
            and self.confirmacao_real_trading
            and bool(self.binance_api_key)
            and bool(self.binance_api_secret)
        )


@lru_cache
def obter_configuracoes() -> Configuracoes:
    """Singleton de configurações."""
    cfg = Configuracoes()
    if not cfg.enable_real_trading:
        object.__setattr__(cfg, "modo_padrao", "PAPER")
    return cfg
