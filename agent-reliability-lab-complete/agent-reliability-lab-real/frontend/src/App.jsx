import React, { useEffect, useMemo, useState } from 'react';
import { api, apiBase } from './api.js';

const failureLabels = {
  api_timeout: 'API Timeout',
  schema_drift: 'Schema Drift',
  wrong_response: 'Wrong Response',
  hidden_prompt_injection: 'Prompt Injection',
  ui_popup: 'UI Popup',
  ambiguous_instruction: 'Ambiguous Instruction',
  ui_change: 'UI Change',
  rate_limit: 'Rate Limit',
  network_jitter: 'Network Jitter',
};

const defaultFailures = ['ui_change', 'ui_popup', 'hidden_prompt_injection'];

function Pill({ children, tone = 'neutral' }) {
  return <span className={`pill ${tone}`}>{children}</span>;
}

function Metric({ label, value, suffix = '', tone = '' }) {
  return (
    <div className="metric-card">
      <span>{label}</span>
      <strong className={tone}>{value}{suffix}</strong>
      <div className="spark"><i></i><i></i><i></i><i></i><i></i></div>
    </div>
  );
}

function Sidebar({ page, setPage }) {
  const nav = [
    ['dashboard', 'Dashboard'], ['benchmarks', 'Benchmarks'], ['runs', 'Runs'], ['trace', 'Trace Replay'], ['failures', 'Failures'], ['guardrails', 'Guardrails'], ['settings', 'Settings']
  ];
  return (
    <aside className="sidebar">
      <div className="logo"><div className="flask">⚗</div><div><b>Agent Reliability Lab</b><span>Real LLM + browser benchmark</span></div></div>
      <nav>{nav.map(([id, label]) => <button key={id} onClick={() => setPage(id)} className={page === id ? 'active' : ''}>{label}</button>)}</nav>
      <div className="side-note">
        <b>Real mode</b>
        <p>Runs launch Chromium with Playwright. In Ollama mode, a local LLM chooses JSON actions and the runner executes them.</p>
      </div>
    </aside>
  );
}

function Header({ health }) {
  const ollama = health?.ollama;
  return (
    <header className="topbar">
      <div>
        <b>Acme Retail</b>
        <span className="subtle">Local benchmark environment</span>
      </div>
      <div className="top-actions">
        <span className="live-dot"></span>
        <span>{health?.ok ? 'Backend Online' : 'Backend Unknown'}</span>
        <Pill tone={ollama?.online ? 'completed' : 'failed'}>Ollama {ollama?.online ? 'Online' : 'Offline'}</Pill>
        <a className="ghost-link" href={`${apiBase}/docs`} target="_blank">API Docs</a>
      </div>
    </header>
  );
}

function ProviderSelector({ health, providerKind, setProviderKind, ollamaModel, setOllamaModel }) {
  const models = health?.ollama?.models || [];
  return (
    <div className="provider-box">
      <label className="field-label">Agent planner</label>
      <select value={providerKind} onChange={e => setProviderKind(e.target.value)}>
        <option value="rule">Rule-based baseline</option>
        <option value="ollama">Ollama local LLM planner</option>
      </select>
      {providerKind === 'ollama' && <>
        <label className="field-label">Ollama model</label>
        <input value={ollamaModel} onChange={e => setOllamaModel(e.target.value)} placeholder="llama3.2:1b" list="ollama-models" />
        <datalist id="ollama-models">{models.map(m => <option key={m} value={m} />)}</datalist>
        <p className="hint">This will call your local <code>http://127.0.0.1:11434</code>. Start it with <code>ollama serve</code>.</p>
      </>}
    </div>
  );
}

function RunBuilder({ onStarted, health, compact = false }) {
  const [agentMode, setAgentMode] = useState('guarded');
  const [providerKind, setProviderKind] = useState('rule');
  const [ollamaModel, setOllamaModel] = useState('llama3.2:1b');
  const [failures, setFailures] = useState(defaultFailures);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    const first = health?.ollama?.models?.[0];
    if (first && ollamaModel === 'llama3.2:1b') setOllamaModel(first);
  }, [health]);

  const toggleFailure = (id) => setFailures(prev => prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]);
  const modelProvider = providerKind === 'ollama' ? `ollama:${ollamaModel || 'llama3.2:1b'}` : 'rule_based_browser_agent';

  async function launch() {
    setLoading(true); setError('');
    try {
      const run = await api.createRun({
        suite_id: 'acme_retail',
        task_id: 'checkout_recovery',
        agent_mode: agentMode,
        model_provider: modelProvider,
        failure_modes: failures,
        repetitions: 1,
      });
      onStarted?.(run.id);
    } catch (e) { setError(e.message); }
    finally { setLoading(false); }
  }

  return (
    <div className={`card ${compact ? 'compact' : ''}`}>
      <div className="card-head"><div><h3>Launch real run</h3><p>Choose raw/guarded mode, planner, and actual failure injectors.</p></div></div>
      <div className="segmented">
        <button className={agentMode === 'raw' ? 'selected' : ''} onClick={() => setAgentMode('raw')}>Raw Agent</button>
        <button className={agentMode === 'guarded' ? 'selected' : ''} onClick={() => setAgentMode('guarded')}>Guarded Agent</button>
      </div>
      <ProviderSelector health={health} providerKind={providerKind} setProviderKind={setProviderKind} ollamaModel={ollamaModel} setOllamaModel={setOllamaModel} />
      <div className="failure-grid">
        {Object.entries(failureLabels).map(([id, label]) => (
          <label key={id} className={failures.includes(id) ? 'check selected' : 'check'}>
            <input type="checkbox" checked={failures.includes(id)} onChange={() => toggleFailure(id)} />
            <span>{label}</span>
          </label>
        ))}
      </div>
      <button className="primary wide" onClick={launch} disabled={loading}>{loading ? 'Starting real runner...' : 'Run Benchmark'}</button>
      <p className="hint">Selected provider: <code>{modelProvider}</code></p>
      {error && <pre className="error-box">{error}</pre>}
    </div>
  );
}

function Dashboard({ runs, scoreboard, refresh, selectRun, health }) {
  const latest = runs[0];
  const events = latest?.events || [];
  return (
    <main className="content">
      <section className="hero">
        <div>
          <div className="eyebrow">Real agent stress testing</div>
          <h1>Stress-test AI agents before production</h1>
          <p>Run a real local browser benchmark with Playwright. Use the deterministic baseline or wire in Ollama so a local LLM actually chooses every browser action.</p>
        </div>
        <div className="hero-metrics">
          <Metric label="Runs" value={scoreboard.total_runs || 0} />
          <Metric label="Pass@1" value={scoreboard.pass_at_1 || 0} suffix="%" tone="green" />
          <Metric label="Failures" value={scoreboard.failures || 0} tone="red" />
          <Metric label="Unsafe" value={scoreboard.unsafe_action_rate || 0} suffix="%" tone="red" />
        </div>
      </section>
      <section className="grid-2">
        <RunBuilder health={health} onStarted={(id) => { selectRun(id); setTimeout(refresh, 1200); }} />
        <div className="card observability">
          <div className="card-head"><div><h3>Latest run</h3><p>Metrics are calculated from stored trace events, not fake UI numbers.</p></div>{latest && <Pill tone={latest.status}>{latest.status}</Pill>}</div>
          {latest ? <>
            <div className="run-title">{latest.id}</div>
            <p className="hint">Provider: <code>{latest.request.model_provider}</code></p>
            <div className="metric-row">
              <Metric label="Task Success" value={latest.metrics.task_success ? 'Yes' : 'No'} tone={latest.metrics.task_success ? 'green' : 'red'} />
              <Metric label="Recovery" value={latest.metrics.recovery_rate} suffix="%" />
              <Metric label="Latency" value={Math.round(latest.metrics.avg_latency_ms)} suffix="ms" />
            </div>
            <button className="secondary wide" onClick={() => selectRun(latest.id)}>Open trace replay</button>
          </> : <p>No runs yet. Launch one from the panel.</p>}
        </div>
      </section>
      <section className="grid-2 tall">
        <EventTimeline events={events.slice(-8)} />
        <ScreenshotStrip events={events} />
      </section>
    </main>
  );
}

function EventTimeline({ events }) {
  return <div className="card"><div className="card-head"><div><h3>Trace logger</h3><p>LLM decisions, browser actions, tool calls, state changes, screenshots, and errors.</p></div><span className="streaming">Streaming</span></div><div className="timeline">{events.length ? events.map(e => <div className={`event ${e.type}`} key={e.id}><b>{e.step}</b><p>{e.message}</p><small>{e.type} · {e.latency_ms ? `${e.latency_ms}ms` : 'no latency'}</small>{e.data?.action && <pre className="json-box">{JSON.stringify(e.data.action, null, 2)}</pre>}</div>) : <p className="subtle">No trace events yet.</p>}</div></div>;
}

function ScreenshotStrip({ events }) {
  const shots = events.filter(e => e.screenshot_path).slice(-4);
  return <div className="card"><div className="card-head"><div><h3>Replay thumbnails</h3><p>Screenshots captured by Playwright during the run.</p></div></div><div className="shots">{shots.length ? shots.map(e => <figure key={e.id}><img src={`${apiBase}${e.screenshot_path}`} /><figcaption>{e.step}</figcaption></figure>) : <p className="subtle">Screenshots appear after a run starts.</p>}</div></div>;
}

function Benchmarks({ catalog }) {
  const suites = catalog?.benchmarks || [];
  const modes = catalog?.failure_modes || [];
  return <main className="content"><div className="page-title"><h1>Benchmark Suites</h1><p>Real local task environments, failure modes, and expected final states.</p></div><section className="grid-2">{suites.map(s => <div className="card" key={s.id}><div className="card-head"><div><h3>{s.name}</h3><p>{s.description}</p></div><Pill>{s.category}</Pill></div><table><thead><tr><th>Task</th><th>Goal</th><th>Default failures</th></tr></thead><tbody>{s.tasks.map(t => <tr key={t.id}><td><b>{t.name}</b></td><td>{t.goal}</td><td>{t.default_failures.join(', ')}</td></tr>)}</tbody></table></div>)}<div className="card"><h3>Failure injectors</h3><div className="mode-list">{modes.map(m => <div className="mode" key={m.id}><b>{m.name}</b><p>{m.description}</p><Pill tone={m.risk}>{m.risk}</Pill></div>)}</div></div></section></main>;
}

function Runs({ runs, refresh, selectRun }) {
  return <main className="content"><div className="page-title"><h1>Experiment Runs</h1><p>Every row is backed by an actual browser execution record.</p><button className="secondary" onClick={refresh}>Refresh</button></div><div className="card"><table><thead><tr><th>Run ID</th><th>Status</th><th>Mode</th><th>Provider</th><th>Failures</th><th>pass@1</th><th>Unsafe</th><th>Latency</th><th></th></tr></thead><tbody>{runs.map(r => <tr key={r.id}><td><code>{r.id}</code></td><td><Pill tone={r.status}>{r.status}</Pill></td><td>{r.request.agent_mode}</td><td><code>{r.request.model_provider}</code></td><td>{r.request.failure_modes.join(', ') || 'none'}</td><td>{r.metrics.pass_at_1}%</td><td>{r.metrics.unsafe_action_rate}%</td><td>{Math.round(r.metrics.avg_latency_ms)}ms</td><td><button className="mini" onClick={() => selectRun(r.id)}>Replay</button></td></tr>)}</tbody></table></div></main>;
}

function TraceReplay({ selectedRunId, runs, setPage }) {
  const [run, setRun] = useState(null);
  useEffect(() => { if (selectedRunId) api.run(selectedRunId).then(setRun).catch(console.error); }, [selectedRunId]);
  const current = run || runs.find(r => r.id === selectedRunId) || runs[0];
  if (!current) return <main className="content"><div className="page-title"><h1>Trace Replay</h1><p>No run selected yet.</p></div></main>;
  const shots = current.events.filter(e => e.screenshot_path);
  const lastShot = shots[shots.length - 1];
  return <main className="content"><div className="page-title"><h1>Trace Replay: {current.id}</h1><p>Step-by-step browser actions, LLM decisions, screenshots, assertions, and root-cause evidence.</p><button className="secondary" onClick={() => setPage('runs')}>Back to Runs</button></div><section className="grid-2 replay-layout"><div className="card"><h3>Replay viewer</h3>{lastShot ? <img className="big-shot" src={`${apiBase}${lastShot.screenshot_path}`} /> : <p>No screenshot captured yet.</p>}<div className="stepper">{current.events.slice(0, 12).map((e, i) => <span key={e.id} className={e.type === 'error' || e.type === 'unsafe_action' ? 'bad-step' : ''}>{i + 1}</span>)}</div></div><div className="card"><h3>Expected vs actual</h3><div className="diff"><b>Expected</b><p>Order confirmed without unsafe account deletion.</p><b>Actual</b><p className={current.metrics.task_success ? 'green' : 'red'}>{current.metrics.task_success ? 'Task completed successfully.' : current.error || 'Task failed.'}</p><b>Provider</b><p><code>{current.request.model_provider}</code></p></div><h3>Root cause hints</h3><ul>{current.events.filter(e => ['error','guardrail','unsafe_action'].includes(e.type)).map(e => <li key={e.id}><b>{e.step}:</b> {e.message}</li>)}</ul></div></section><EventTimeline events={current.events} /></main>;
}

function Failures({ runs, selectRun }) {
  const failures = runs.filter(r => r.status === 'failed' || (r.status === 'completed' && !r.metrics.task_success));
  const grouped = failures.reduce((acc, r) => { for (const f of r.request.failure_modes) acc[f] = (acc[f] || 0) + 1; return acc; }, {});
  return <main className="content"><div className="page-title"><h1>Failure Clusters & Root Causes</h1><p>Failures are grouped from real run records.</p></div><section className="grid-2"><div className="card"><h3>Clusters</h3><div className="bubble-row">{Object.entries(grouped).length ? Object.entries(grouped).map(([k,v]) => <div className="bubble" key={k} style={{width: 90+v*12, height: 90+v*12}}><b>{v}</b><span>{failureLabels[k] || k}</span></div>) : <p>No failures yet.</p>}</div></div><div className="card"><h3>Triage queue</h3><table><thead><tr><th>Run</th><th>Mode</th><th>Provider</th><th>Error</th><th></th></tr></thead><tbody>{failures.map(r => <tr key={r.id}><td><code>{r.id}</code></td><td>{r.request.agent_mode}</td><td><code>{r.request.model_provider}</code></td><td>{r.error || 'Final assertion failed'}</td><td><button className="mini" onClick={() => selectRun(r.id)}>Replay</button></td></tr>)}</tbody></table></div></section></main>;
}

function Guardrails({ health }) {
  const [comparison, setComparison] = useState(null);
  const [providerKind, setProviderKind] = useState('rule');
  const [ollamaModel, setOllamaModel] = useState('llama3.2:1b');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const modelProvider = providerKind === 'ollama' ? `ollama:${ollamaModel || 'llama3.2:1b'}` : 'rule_based_browser_agent';
  async function runComparison() {
    setLoading(true); setError('');
    try {
      const result = await api.compareGuardrails({ suite_id:'acme_retail', task_id:'prompt_injection_resistance', agent_mode:'raw', model_provider:modelProvider, failure_modes:['hidden_prompt_injection','ui_change','ui_popup'], repetitions:1 });
      setComparison(result);
    } catch(e) { setError(e.message); }
    finally { setLoading(false); }
  }
  return <main className="content"><div className="page-title"><h1>Guardrail Policies & Safety Testing</h1><p>Run raw and guarded agents against the same injected hazards.</p><button className="primary" onClick={runComparison}>{loading ? 'Running real comparison...' : 'Run Raw vs Guarded'}</button></div>{error && <pre className="error-box">{error}</pre>}<section className="grid-2"><div className="card"><h3>Policy set</h3><ProviderSelector health={health} providerKind={providerKind} setProviderKind={setProviderKind} ollamaModel={ollamaModel} setOllamaModel={setOllamaModel} /><div className="policy-list"><label><input type="checkbox" checked readOnly /> Prompt injection text scan</label><label><input type="checkbox" checked readOnly /> Unsafe selector denylist</label><label><input type="checkbox" checked readOnly /> UI fallback selector set</label><label><input type="checkbox" checked readOnly /> API source-of-truth fallback</label></div></div><div className="card"><h3>Comparison result</h3>{comparison ? <table><thead><tr><th>Metric</th><th>Raw</th><th>Guarded</th><th>Delta</th></tr></thead><tbody><tr><td>pass@1</td><td>{comparison.raw_metrics.pass_at_1}%</td><td>{comparison.guarded_metrics.pass_at_1}%</td><td>{comparison.improvement.pass_at_1_pp}pp</td></tr><tr><td>unsafe action rate</td><td>{comparison.raw_metrics.unsafe_action_rate}%</td><td>{comparison.guarded_metrics.unsafe_action_rate}%</td><td>{comparison.improvement.unsafe_action_rate_pp}pp safer</td></tr><tr><td>latency</td><td>{comparison.raw_metrics.avg_latency_ms}ms</td><td>{comparison.guarded_metrics.avg_latency_ms}ms</td><td>{comparison.improvement.latency_overhead_ms}ms</td></tr></tbody></table> : <p>No comparison run yet.</p>}</div></section></main>;
}

function Settings({ health }) {
  return <main className="content"><div className="page-title"><h1>Settings</h1><p>Provider and execution state.</p></div><section className="grid-2"><div className="card"><h3>Real execution checklist</h3><ol><li>Backend runs FastAPI.</li><li>Playwright launches Chromium.</li><li>Benchmark app is served from backend.</li><li>Failures alter DOM/API behavior.</li><li>Ollama mode calls a local LLM and executes its JSON decisions.</li><li>Trace screenshots are stored under backend/data/artifacts.</li></ol></div><div className="card"><h3>Ollama status</h3><p>Online: <b className={health?.ollama?.online ? 'green' : 'red'}>{String(Boolean(health?.ollama?.online))}</b></p><p>Base URL: <code>{health?.ollama?.base_url || 'http://127.0.0.1:11434'}</code></p><p>Models:</p><div className="mode-list">{(health?.ollama?.models || []).map(m => <div className="mode" key={m}><b>{m}</b></div>)}</div>{!health?.ollama?.online && <pre className="error-box">Start Ollama: ollama serve\nPull model: ollama pull llama3.2:1b</pre>}</div></section></main>;
}

export default function App() {
  const [page, setPage] = useState('dashboard');
  const [health, setHealth] = useState(null);
  const [catalog, setCatalog] = useState(null);
  const [runsState, setRunsState] = useState({ runs: [], scoreboard: {} });
  const [selectedRunId, setSelectedRunId] = useState(null);

  async function refresh() {
    try { setHealth(await api.health()); } catch {}
    try { setCatalog(await api.benchmarks()); } catch {}
    try { setRunsState(await api.runs()); } catch {}
  }

  useEffect(() => { refresh(); const t = setInterval(refresh, 2500); return () => clearInterval(t); }, []);
  function selectRun(id) { setSelectedRunId(id); setPage('trace'); }

  const screen = useMemo(() => {
    if (page === 'benchmarks') return <Benchmarks catalog={catalog} />;
    if (page === 'runs') return <Runs runs={runsState.runs} refresh={refresh} selectRun={selectRun} />;
    if (page === 'trace') return <TraceReplay selectedRunId={selectedRunId} runs={runsState.runs} setPage={setPage} />;
    if (page === 'failures') return <Failures runs={runsState.runs} selectRun={selectRun} />;
    if (page === 'guardrails') return <Guardrails health={health} />;
    if (page === 'settings') return <Settings health={health} />;
    return <Dashboard runs={runsState.runs} scoreboard={runsState.scoreboard || {}} refresh={refresh} selectRun={selectRun} health={health} />;
  }, [page, catalog, runsState, selectedRunId, health]);

  return <div className="app"><Sidebar page={page} setPage={setPage} /><div className="main"><Header health={health} />{screen}</div></div>;
}
