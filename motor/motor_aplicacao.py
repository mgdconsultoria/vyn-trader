"""
Motor principal — orquestra dados, estratégia, risco e trading.
Arquitetura orientada a eventos com processamento assíncrono.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from decimal import Decimal

from config.settings import obter_configuracoes
from data.binance_client import ClienteBinance
from data.market_data_service import ServicoDadosMercado
from data.websocket_manager import GerenciadorWebSocket
from events.event_bus import BarramentoEventos
from events.event_types import EventoBase, TipoEvento
from llm.llm_auditor import AuditorLLM
from monitoring.healthcheck import VerificadorSaude
from monitoring.metrics_service import ServicoMetricas
from monitoring.watchdog import Watchdog
from motor.maquina_estados import EstadoSistema, MaquinaEstados
from risk.risk_manager import GerenciadorRisco, ResultadoRiscoEnum
from storage.models import MarketCandle, Position
from storage.trade_repository import RepositorioTrades
from strategy.signal_engine import MotorSinais
from trading.order_manager import GerenciadorOrdens
from trading.position_manager import GerenciadorPosicoes
from util.logs import configurar_logs, registrar_evento


class MotorAplicacao:
    """
    Núcleo do Vyn Trader.
    Inicia em PAPER; nunca executa real sem gates explícitos.
    """

    def __init__(self) -> None:
        configurar_logs()
        self._cfg = obter_configuracoes()
        self._barramento = BarramentoEventos()
        self._estados = MaquinaEstados()
        self._estados.definir_modo(
            "REAL" if self._cfg.trading_real_permitido() else "PAPER"
        )
        self._dados = ServicoDadosMercado()
        self._binance = ClienteBinance()
        self._sinais = MotorSinais(self._dados)
        self._risco = GerenciadorRisco(self._dados)
        self._repo = RepositorioTrades()
        self._posicoes = GerenciadorPosicoes(self._repo)
        self._ordens = GerenciadorOrdens()
        self._llm = AuditorLLM()
        self._metricas = ServicoMetricas()
        self._saude = VerificadorSaude()
        self._ws: GerenciadorWebSocket | None = None
        self._watchdog: Watchdog | None = None
        self._equity = self._cfg.paper_saldo_inicial_usdt
        self._logs_decisao: list[dict] = []
        self._alertas: list[dict] = []
        self._ultima_analise: datetime | None = None
        self._snapshot_ui: dict = {}
        self._lock = asyncio.Lock()

    @property
    def estados(self) -> MaquinaEstados:
        return self._estados

    @property
    def barramento(self) -> BarramentoEventos:
        return self._barramento

    def obter_estado_completo(self) -> dict:
        """Snapshot para API/UI."""
        sinal = self._sinais.ultimo_sinal
        return {
            "estado": self._estados.estado.value,
            "modo": self._estados.modo,
            "simbolo": self._cfg.simbolo,
            "preco_atual": str(self._dados.preco_atual),
            "equity": self._equity,
            "enable_real_trading": self._cfg.enable_real_trading,
            "sinal": sinal.model_dump(mode="json") if sinal else None,
            "mercado": self._dados.snapshot_completo(),
            "posicoes": [p.model_dump(mode="json") for p in self._posicoes.listar_abertas()],
            "metricas": self._metricas.snapshot(),
            "bloqueios_risco": self._risco.bloqueios_ativos,
            "logs_decisao": self._logs_decisao[-100:],
            "alertas": self._alertas[-20:],
            "ultima_analise": self._ultima_analise.isoformat() if self._ultima_analise else None,
            "llm": {},
        }

    async def iniciar(self) -> None:
        """Boot completo do sistema."""
        self._estados.transicionar(EstadoSistema.INICIALIZANDO, "Inicialização")
        await self._barramento.iniciar()
        self._barramento.inscrever_global(self._ao_evento)

        saude = await self._saude.verificar_tudo()
        if saude["binance"]:
            await self._barramento.publicar(
                EventoBase(
                    tipo=TipoEvento.CONEXAO_BINANCE_ESTABELECIDA,
                    modulo_origem="motor",
                )
            )
        else:
            self._adicionar_alerta("CRITICAL", "Falha conexão Binance")
            self._estados.transicionar(EstadoSistema.ERRO, "Binance indisponível")

        self._estados.transicionar(EstadoSistema.SINCRONIZANDO_DADOS, "Backfill")
        await self._backfill()

        await self._posicoes.carregar()
        if self._posicoes.listar_abertas():
            self._estados.transicionar(EstadoSistema.POSICAO_ABERTA, "Posição restaurada")
        else:
            self._estados.transicionar(EstadoSistema.AGUARDANDO_ENTRADA, "Pronto")

        self._ws = GerenciadorWebSocket(self._barramento, self._ao_candle)
        await self._ws.iniciar()

        self._watchdog = Watchdog(
            self._dados,
            self._barramento,
            lambda: self._estados.estado.value,
        )
        await self._watchdog.iniciar()

        asyncio.create_task(self._loop_analise())
        registrar_evento("motor", "sistema_iniciado", motivo=f"Modo {self._estados.modo}")

    async def parar(self) -> None:
        if self._ws:
            await self._ws.parar()
        if self._watchdog:
            await self._watchdog.parar()
        await self._barramento.parar()
        await self._saude.fechar()
        await self._binance.fechar()

    async def _backfill(self) -> None:
        """Carrega histórico 6h por timeframe."""
        for tf in self._cfg.lista_timeframes():
            candles = await self._binance.obter_klines(tf, limite=500)
            for c in candles:
                self._dados.adicionar_candle(c)
        try:
            preco = await self._binance.obter_preco_atual()
            self._dados.definir_preco_atual(preco)
        except Exception:
            pass

    async def _ao_candle(
        self,
        candle: MarketCandle | None,
        preco: Decimal | None = None,
        spread_bps: float = 0.0,
    ) -> None:
        """Callback de WS — candle ou tick de book."""
        async with self._lock:
            if preco is not None:
                self._dados.definir_preco_atual(preco, spread_bps)
                await self._posicoes.atualizar_pnl(preco)
                await self._verificar_saidas(preco)
                return

            if candle is None:
                return

            fechado = self._dados.adicionar_candle(candle)
            self._metricas.registrar_candle()

            if fechado:
                await self._barramento.publicar(
                    EventoBase(
                        tipo=TipoEvento.NOVO_CANDLE,
                        modulo_origem="motor",
                        payload={"timeframe": candle.timeframe},
                    )
                )

    async def _loop_analise(self) -> None:
        """Loop periódico de análise — não a cada tick 1s."""
        while True:
            await asyncio.sleep(5)
            try:
                await self._analisar()
            except Exception as erro:
                self._metricas.registrar_erro("motor")
                registrar_evento("motor", "erro_analise", motivo=str(erro))

    async def _analisar(self) -> None:
        async with self._lock:
            if self._estados.estado in (EstadoSistema.ERRO, EstadoSistema.RECONECTANDO):
                return

            self._estados.transicionar(EstadoSistema.ANALISANDO, "Ciclo análise")
            self._ultima_analise = datetime.now(timezone.utc)

            sinal = self._sinais.avaliar()
            await self._repo.salvar_sinal(sinal)
            self._metricas.registrar_sinal()

            await self._barramento.publicar(
                EventoBase(
                    tipo=TipoEvento.SINAL_DETECTADO,
                    modulo_origem="motor",
                    payload=sinal.model_dump(mode="json"),
                )
            )

            self._adicionar_log(
                "sinal_detectado",
                sinal.direcao,
                str(sinal.motivo_detalhado.get("fatores_positivos", [])),
            )

            if sinal.direcao == "NEUTRO":
                self._estados.transicionar(
                    EstadoSistema.AGUARDANDO_ENTRADA
                    if not self._posicoes.listar_abertas()
                    else EstadoSistema.POSICAO_ABERTA,
                    "Sinal neutro",
                )
                return

            status_llm = await self._llm.verificar_status()
            decisao_llm = await self._llm.auditar_sinal(
                sinal, self._dados.snapshot_completo()
            )
            if decisao_llm and decisao_llm.parecer == "DISCORDA":
                self._metricas.registrar_sinal(rejeitado=True)
                self._adicionar_log("entrada_rejeitada", "LLM", decisao_llm.explicacao)
                await self._barramento.publicar(
                    EventoBase(
                        tipo=TipoEvento.ENTRADA_REJEITADA,
                        modulo_origem="llm",
                        payload={"motivo": "Auditor LLM discorda"},
                    )
                )
                return

            ws_instavel = self._ws.instavel() if self._ws else False
            resultado = self._risco.avaliar_entrada(
                sinal,
                self._posicoes.listar_abertas(),
                self._equity,
                self._estados.estado.value,
                ws_instavel,
            )

            if resultado.status != ResultadoRiscoEnum.APROVADO:
                self._metricas.registrar_sinal(rejeitado=True)
                self._adicionar_log("entrada_rejeitada", resultado.codigo, resultado.motivo)
                await self._barramento.publicar(
                    EventoBase(
                        tipo=TipoEvento.ENTRADA_REJEITADA,
                        modulo_origem="risk",
                        payload={"motivo": resultado.motivo, "codigo": resultado.codigo},
                    )
                )
                if resultado.status == ResultadoRiscoEnum.BLOQUEIO_TEMPORARIO:
                    self._estados.transicionar(EstadoSistema.BLOQUEADO_RISCO, resultado.motivo)
                return

            if self._posicoes.listar_abertas():
                self._estados.transicionar(EstadoSistema.POSICAO_ABERTA, "Já em posição")
                return

            tamanho = Decimal(str(resultado.tamanho_sugerido or 0))
            if tamanho <= 0:
                return

            posicao = Position(
                simbolo=self._cfg.simbolo,
                direcao=sinal.direcao,
                tamanho=tamanho,
                preco_entrada=sinal.entrada_sugerida,
                stop_loss=sinal.stop_loss,
                take_profit=sinal.take_profit,
                modo=self._estados.modo,
            )
            trade = await self._ordens.executar_entrada(
                posicao, self._dados.preco_atual
            )
            await self._posicoes.adicionar(posicao)
            await self._repo.salvar_trade(trade)

            await self._barramento.publicar(
                EventoBase(
                    tipo=TipoEvento.ENTRADA_APROVADA,
                    modulo_origem="motor",
                )
            )
            await self._barramento.publicar(
                EventoBase(
                    tipo=TipoEvento.POSICAO_ABERTA,
                    modulo_origem="motor",
                    payload=posicao.model_dump(mode="json"),
                )
            )
            self._estados.transicionar(EstadoSistema.POSICAO_ABERTA, "Entrada executada")
            self._adicionar_log(
                "entrada_aprovada",
                sinal.direcao,
                f"Entrada {posicao.preco_entrada} stop {posicao.stop_loss} take {posicao.take_profit}",
            )

            estado = self.obter_estado_completo()
            estado["llm"] = status_llm
            if decisao_llm:
                estado["llm"]["ultima_decisao"] = decisao_llm.model_dump(mode="json")
            self._snapshot_ui = estado

    async def _verificar_saidas(self, preco: Decimal) -> None:
        for pos, acao, motivo in await self._posicoes.verificar_saidas(preco):
            trade = await self._ordens.executar_saida(pos, preco, acao)
            pnl = trade.pnl_realizado or Decimal("0")
            await self._repo.salvar_trade(trade)
            await self._posicoes.fechar(pos.id, pnl)
            self._equity += float(pnl)
            self._risco.registrar_trade_fechado(
                float(pnl), acao == "STOP", pos.direcao
            )
            self._metricas.registrar_trade_fechado(float(pnl))
            tipo_evento = (
                TipoEvento.STOP_ATINGIDO if acao == "STOP" else TipoEvento.TAKE_ATINGIDO
            )
            await self._barramento.publicar(
                EventoBase(
                    tipo=tipo_evento,
                    modulo_origem="motor",
                    payload={"motivo": motivo, "pnl": str(pnl)},
                )
            )
            self._estados.transicionar(EstadoSistema.AGUARDANDO_ENTRADA, motivo)

    async def _ao_evento(self, evento: EventoBase) -> None:
        if evento.tipo == TipoEvento.WEBSOCKET_DESCONECTADO:
            self._estados.transicionar(EstadoSistema.RECONECTANDO, "WS caiu")
            self._adicionar_alerta("WARNING", "WebSocket desconectado")
        elif evento.tipo == TipoEvento.WEBSOCKET_RECONECTADO:
            if self._estados.estado == EstadoSistema.RECONECTANDO:
                self._estados.transicionar(EstadoSistema.AGUARDANDO_ENTRADA, "WS ok")

    def _adicionar_log(self, evento: str, decisao: str, motivo: str) -> None:
        self._logs_decisao.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "evento": evento,
            "decisao": decisao,
            "motivo": motivo,
        })

    def _adicionar_alerta(self, severidade: str, mensagem: str) -> None:
        self._alertas.append({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "severidade": severidade,
            "mensagem": mensagem,
        })
