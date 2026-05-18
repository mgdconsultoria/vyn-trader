"""
Motor de backtest com ordem temporal e custos simulados.
Evita lookahead — processa candle a candle.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

from config.settings import obter_configuracoes
from data.market_data_service import ServicoDadosMercado
from storage.models import MarketCandle
from strategy.signal_engine import MotorSinais


@dataclass
class ResultadoBacktest:
    total_trades: int
    wins: int
    pnl_total: float
    max_drawdown: float


def executar_backtest(candles: list[MarketCandle]) -> ResultadoBacktest:
    """
    Simula estratégia em série histórica.
    Inclui slippage e taxa simplificados.
    """
    cfg = obter_configuracoes()
    servico = ServicoDadosMercado()
    motor = MotorSinais(servico)

    pnl_total = 0.0
    wins = 0
    trades = 0
    equity = cfg.paper_saldo_inicial_usdt
    pico = equity
    max_dd = 0.0
    posicao = None

    for candle in candles:
        servico.adicionar_candle(candle)
        if not candle.fechado:
            continue
        sinal = motor.avaliar()
        if sinal.direcao == "NEUTRO" or not sinal.stop_loss:
            continue

        if posicao is None and sinal.direcao in ("LONG", "SHORT"):
            posicao = {
                "direcao": sinal.direcao,
                "entrada": float(sinal.entrada_sugerida or candle.fechamento),
                "stop": float(sinal.stop_loss),
                "take": float(sinal.take_profit),
            }
        elif posicao:
            preco = float(candle.fechamento)
            fechar = False
            if posicao["direcao"] == "LONG":
                if preco <= posicao["stop"] or preco >= posicao["take"]:
                    fechar = True
                    pnl = (preco - posicao["entrada"]) / posicao["entrada"] * equity * 0.01
            else:
                if preco >= posicao["stop"] or preco <= posicao["take"]:
                    fechar = True
                    pnl = (posicao["entrada"] - preco) / posicao["entrada"] * equity * 0.01

            if fechar:
                custo = pnl * (cfg.paper_taxa_taker + cfg.paper_slippage_bps / 10000)
                pnl -= abs(custo)
                pnl_total += pnl
                equity += pnl
                trades += 1
                if pnl > 0:
                    wins += 1
                pico = max(pico, equity)
                dd = (pico - equity) / pico * 100 if pico else 0
                max_dd = max(max_dd, dd)
                posicao = None

    return ResultadoBacktest(trades, wins, pnl_total, max_dd)


def carregar_csv(caminho: Path) -> list[MarketCandle]:
    """Carrega candles de CSV exportado."""
    candles = []
    with caminho.open() as f:
        leitor = csv.DictReader(f)
        for linha in leitor:
            from datetime import datetime, timezone
            candles.append(
                MarketCandle(
                    simbolo="BTCUSDT",
                    timeframe="1m",
                    abertura_ts=datetime.fromisoformat(linha["timestamp"]),
                    fechamento_ts=datetime.fromisoformat(linha["timestamp"]),
                    abertura=Decimal(linha["open"]),
                    maxima=Decimal(linha["high"]),
                    minima=Decimal(linha["low"]),
                    fechamento=Decimal(linha["close"]),
                    volume=Decimal(linha["volume"]),
                    fechado=True,
                    fonte="rest",
                )
            )
    return candles


def main() -> None:
    parser = argparse.ArgumentParser(description="Backtest Vyn Trader")
    parser.add_argument("--csv", type=Path, help="Arquivo CSV de candles")
    args = parser.parse_args()

    if args.csv and args.csv.exists():
        candles = carregar_csv(args.csv)
    else:
        print("Gerando candles sintéticos para demonstração...")
        from datetime import datetime, timezone
        candles = []
        p = 60000.0
        for i in range(500):
            p += (i % 10 - 5) * 5
            candles.append(
                MarketCandle(
                    simbolo="BTCUSDT",
                    timeframe="1m",
                    abertura_ts=datetime(2026, 1, 1, tzinfo=timezone.utc),
                    fechamento_ts=datetime(2026, 1, 1, tzinfo=timezone.utc),
                    abertura=Decimal(str(p - 10)),
                    maxima=Decimal(str(p + 50)),
                    minima=Decimal(str(p - 50)),
                    fechamento=Decimal(str(p)),
                    volume=Decimal("100"),
                    fechado=True,
                )
            )

    resultado = executar_backtest(candles)
    print(f"Trades: {resultado.total_trades}")
    print(f"Wins: {resultado.wins}")
    print(f"PnL total: {resultado.pnl_total:.2f} USDT")
    print(f"Max drawdown: {resultado.max_drawdown:.2f}%")


if __name__ == "__main__":
    main()
