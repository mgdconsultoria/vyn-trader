import { useEffect, useState, useCallback } from 'react';
import Plot from 'react-plotly.js';
import type { EstadoApp } from './tipos';

const WS_URL = `ws://${window.location.hostname}:8000/ws/eventos`;

export default function App() {
  const [estado, setEstado] = useState<EstadoApp | null>(null);
  const [conectado, setConectado] = useState(false);

  const aplicarEstado = useCallback((dados: EstadoApp) => {
    setEstado(dados);
  }, []);

  useEffect(() => {
    fetch('/api/estado')
      .then((r) => r.json())
      .then(aplicarEstado)
      .catch(console.error);

    const ws = new WebSocket(WS_URL);
    ws.onopen = () => setConectado(true);
    ws.onclose = () => setConectado(false);
    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data);
        if (msg.tipo === 'atualizacao_ui') aplicarEstado(msg.dados);
      } catch {
        /* ignorar */
      }
    };
    return () => ws.close();
  }, [aplicarEstado]);

  const sinal = estado?.sinal;
  const mercado = estado?.mercado;
  const tendencias = mercado?.tendencias || {};
  const candles = mercado?.candles_1m || [];

  const graficoDados = {
    x: candles.map((c) => c.ts),
    open: candles.map((c) => c.o),
    high: candles.map((c) => c.h),
    low: candles.map((c) => c.l),
    close: candles.map((c) => c.c),
    type: 'candlestick' as const,
    name: 'BTCUSDT 1m',
  };

  return (
    <div className="app">
      <h1>Vyn Trader</h1>
      <p style={{ color: 'var(--muted)' }}>
        Análise assistida BTCUSDT Futures —{' '}
        <strong>{estado?.modo || 'PAPER'}</strong>
        {estado?.enable_real_trading ? ' ⚠️ Real habilitado na config' : ' (simulação)'}
      </p>

      {estado?.alertas?.slice(-3).map((a, i) => (
        <div key={i} className={`alerta ${a.severidade?.toLowerCase()}`}>
          {a.mensagem}
        </div>
      ))}

      <div className="grid" style={{ marginTop: '1rem' }}>
        <div className="card">
          <h3>Status geral</h3>
          <p>Robô: <strong>{estado?.estado}</strong></p>
          <p>WS UI: {conectado ? '🟢' : '🔴'}</p>
          <p>Binance: {estado?.saude?.binance ? '🟢' : '🔴'}</p>
          <p>Preço: <strong>{estado?.preco_atual}</strong></p>
          <p>Equity: {estado?.equity?.toFixed(2)} USDT</p>
        </div>

        <div className="card">
          <h3>Ollama</h3>
          <p>Status: {estado?.llm?.online ? '🟢 Online' : '🔴 Offline'}</p>
          <p>Modelo: {estado?.llm?.modelo}</p>
        </div>

        <div className="card">
          <h3>Sinal atual</h3>
          <p className={sinal?.direcao === 'LONG' ? 'alta' : sinal?.direcao === 'SHORT' ? 'baixa' : 'lateral'}>
            {sinal?.direcao || 'NEUTRO'}
          </p>
          <p>Confiança: {sinal?.confianca?.toFixed(1)}%</p>
          <p>Entrada: {sinal?.entrada_sugerida}</p>
          <p>Stop: {sinal?.stop_loss}</p>
          <p>Take: {sinal?.take_profit}</p>
          <p>RR: {sinal?.risco_retorno}</p>
        </div>
      </div>

      <div className="card" style={{ marginTop: '1rem' }}>
        <h3>Tendência por timeframe</h3>
        <div className="grid">
          {['1s', '1m', '5m', '15m'].map((tf) => {
            const t = tendencias[tf];
            const cls = t?.direcao === 'ALTA' ? 'alta' : t?.direcao === 'BAIXA' ? 'baixa' : 'lateral';
            return (
              <div key={tf}>
                <strong>{tf}</strong>: <span className={cls}>{t?.direcao || '—'}</span>
                {' '}({t?.forca?.toFixed(0)}%)
              </div>
            );
          })}
        </div>
      </div>

      {sinal?.motivo_detalhado && (
        <div className="card" style={{ marginTop: '1rem' }}>
          <h3>Motivo da decisão</h3>
          <p><strong>Positivos:</strong></p>
          <ul>
            {(sinal.motivo_detalhado.fatores_positivos || []).map((f: string, i: number) => (
              <li key={i}>{f}</li>
            ))}
          </ul>
          <p><strong>Negativos:</strong></p>
          <ul>
            {(sinal.motivo_detalhado.fatores_negativos || []).map((f: string, i: number) => (
              <li key={i}>{f}</li>
            ))}
          </ul>
          <p><em>{sinal.motivo_detalhado.cenario_rejeitado}</em></p>
        </div>
      )}

      <div className="card" style={{ marginTop: '1rem' }}>
        <h3>Gráfico 1m</h3>
        {candles.length > 0 && (
          <Plot
            data={[graficoDados]}
            layout={{
              paper_bgcolor: '#161b22',
              plot_bgcolor: '#0d1117',
              font: { color: '#e6edf3' },
              xaxis: { rangeslider: { visible: false } },
              height: 400,
              margin: { t: 30, r: 20, b: 40, l: 50 },
            }}
            config={{ responsive: true }}
            style={{ width: '100%' }}
          />
        )}
      </div>

      <div className="grid" style={{ marginTop: '1rem' }}>
        <div className="card">
          <h3>Posições abertas</h3>
          <table>
            <thead>
              <tr>
                <th>Direção</th>
                <th>Tamanho</th>
                <th>Entrada</th>
                <th>PnL</th>
              </tr>
            </thead>
            <tbody>
              {(estado?.posicoes || []).map((p) => (
                <tr key={p.id}>
                  <td>{p.direcao}</td>
                  <td>{p.tamanho}</td>
                  <td>{p.preco_entrada}</td>
                  <td className={Number(p.pnl_nao_realizado) >= 0 ? 'alta' : 'baixa'}>
                    {p.pnl_nao_realizado}
                  </td>
                </tr>
              ))}
              {!estado?.posicoes?.length && (
                <tr><td colSpan={4}>Nenhuma posição aberta</td></tr>
              )}
            </tbody>
          </table>
        </div>

        <div className="card">
          <h3>Bloqueios de risco</h3>
          <ul>
            {(estado?.bloqueios_risco || []).map((b, i) => (
              <li key={i}>{b}</li>
            ))}
            {!estado?.bloqueios_risco?.length && <li>Nenhum bloqueio ativo</li>}
          </ul>
        </div>

        <div className="card">
          <h3>Métricas</h3>
          <p>Candles: {estado?.metricas?.candles_processados}</p>
          <p>Sinais: {estado?.metricas?.sinais_gerados}</p>
          <p>Rejeitados: {estado?.metricas?.sinais_rejeitados}</p>
          <p>Winrate: {estado?.metricas?.winrate_pct}%</p>
          <p>Uptime: {estado?.metricas?.uptime_segundos}s</p>
        </div>
      </div>

      <div className="card" style={{ marginTop: '1rem' }}>
        <h3>Logs de decisão</h3>
        <div className="logs">
          {(estado?.logs_decisao || []).slice().reverse().map((log, i) => (
            <div key={i} className="log-linha">
              [{log.timestamp}] {log.evento} — {log.decisao}: {log.motivo}
            </div>
          ))}
        </div>
      </div>

      <div className="disclaimer">
        <strong>Aviso de risco:</strong> Este software é para estudo e simulação. Trading de futuros
        envolve alto risco de perda. Sinais são probabilísticos, não garantias de lucro.
        O sistema inicia em paper trading. Ordens reais exigem confirmação explícita.
      </div>
    </div>
  );
}
