import { useEffect, useState } from "react";
import { api } from "../lib/api";
import { useToast } from "../Toast";

const TABS = ["LLM", "Embeddings", "Re-ranker", "OCR", "Search", "Themes"];

const PROVIDERS = {
  llm: ["none", "anthropic", "openai", "azure-openai", "kimi", "kimchi", "ollama", "custom"],
  embedding: ["sentence-transformers", "openai", "cohere", "custom"],
  reranker: ["local", "cohere", "custom", "none"],
  ocr: ["none", "azure-cognitive", "google-vision", "custom"],
};

function Field({ label, children }) {
  return (
    <label className="block">
      <span className="mb-1 block text-sm font-medium text-slate-600">{label}</span>
      {children}
    </label>
  );
}

const inputCls =
  "w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-indigo-400 focus:outline-none";

function SecretInput({ group, secrets, onChange }) {
  const [reveal, setReveal] = useState(false);
  const info = secrets?.[group];
  return (
    <Field label={`API Key ${info?.configured ? "(configured ✓ — leave blank to keep)" : ""}`}>
      <div className="flex gap-2">
        <input
          type={reveal ? "text" : "password"}
          placeholder={info?.configured ? "••••••••" : "paste API key"}
          onChange={(e) => onChange(e.target.value)}
          className={inputCls}
          autoComplete="off"
        />
        <button type="button" onClick={() => setReveal((r) => !r)}
                className="rounded-lg border border-slate-300 px-3 text-xs">
          {reveal ? "hide" : "show"}
        </button>
      </div>
    </Field>
  );
}

function TestButton({ group }) {
  const [state, setState] = useState(null);
  const run = async () => {
    setState({ busy: true });
    try {
      const r = await api.testConnection(group);
      setState(r);
    } catch (e) {
      setState({ ok: false, detail: e.message });
    }
  };
  return (
    <div className="flex items-center gap-3">
      <button type="button" onClick={run}
              className="rounded-lg border border-indigo-300 px-4 py-2 text-sm text-indigo-700 hover:bg-indigo-50">
        Test Connection
      </button>
      {state?.busy && <span className="text-sm text-slate-400">testing…</span>}
      {state && !state.busy && (
        <span className={`text-sm ${state.ok ? "text-emerald-600" : "text-red-600"}`}>
          {state.ok ? "✓" : "✗"} {state.detail}
          {state.latency_ms != null && ` (${state.latency_ms} ms)`}
        </span>
      )}
    </div>
  );
}

function ModelPicker({ group, cfg, setCfg, catalog }) {
  const models = catalog?.models || [];
  const detail = catalog?.detail;
  const inCatalog = models.includes(cfg.model);
  const [manual, setManual] = useState(false);
  const useSelect = models.length > 0 && !manual;

  return (
    <Field label="Model">
      {useSelect ? (
        <select
          value={cfg.model}
          onChange={(e) => setCfg({ ...cfg, model: e.target.value })}
          className={inputCls}
        >
          {!inCatalog && cfg.model && (
            <option value={cfg.model}>{cfg.model} (current — not in catalog!)</option>
          )}
          {models.map((m) => <option key={m} value={m}>{m}</option>)}
        </select>
      ) : (
        <input value={cfg.model}
               onChange={(e) => setCfg({ ...cfg, model: e.target.value })}
               className={inputCls} placeholder="model name" />
      )}
      <p className="mt-1 flex items-center gap-2 text-xs text-slate-400">
        {models.length > 0 ? (
          <>
            <span className={inCatalog ? "" : "text-red-500"}>
              {inCatalog
                ? `✓ ${models.length} models available from this provider`
                : `⚠ "${cfg.model}" is not offered by this provider`}
            </span>
            <button type="button" onClick={() => setManual((v) => !v)}
                    className="text-indigo-500 hover:underline">
              {manual ? "choose from catalog" : "type manually"}
            </button>
          </>
        ) : (
          <span>{detail || "No model catalog available — enter the model name."}</span>
        )}
      </p>
    </Field>
  );
}

function ProviderTab({ group, cfg, setCfg, secrets, setSecret, extra, modelCatalog }) {
  return (
    <div className="max-w-lg space-y-4">
      <Field label="Provider">
        <select value={cfg.provider}
                onChange={(e) => setCfg({ ...cfg, provider: e.target.value })}
                className={inputCls}>
          {PROVIDERS[group].map((p) => <option key={p}>{p}</option>)}
        </select>
      </Field>
      {"model" in cfg && (
        <ModelPicker group={group} cfg={cfg} setCfg={setCfg}
                     catalog={modelCatalog} />
      )}
      {"base_url" in cfg && (
        <Field label="Base URL (optional)">
          <input value={cfg.base_url} onChange={(e) => setCfg({ ...cfg, base_url: e.target.value })} className={inputCls} />
        </Field>
      )}
      {"endpoint" in cfg && (
        <Field label="Endpoint">
          <input value={cfg.endpoint} onChange={(e) => setCfg({ ...cfg, endpoint: e.target.value })} className={inputCls} />
        </Field>
      )}
      {extra}
      <SecretInput group={group} secrets={secrets} onChange={setSecret} />
      <TestButton group={group} />
    </div>
  );
}

function ThemesTab({ taxonomy, setTaxonomy, minHits, setMinHits }) {
  const [newTheme, setNewTheme] = useState("");
  return (
    <div className="max-w-2xl space-y-4">
      <Field label="Minimum distinct keyword hits to tag a theme">
        <input type="number" min={1} value={minHits}
               onChange={(e) => setMinHits(Number(e.target.value))}
               className="w-24 rounded-lg border border-slate-300 px-3 py-2 text-sm" />
      </Field>
      {Object.entries(taxonomy).map(([theme, keywords]) => (
        <div key={theme} className="rounded-lg border border-slate-200 bg-white p-3">
          <div className="mb-2 flex items-center justify-between">
            <span className="font-medium">{theme}</span>
            <button onClick={() => {
              const t = { ...taxonomy };
              delete t[theme];
              setTaxonomy(t);
            }} className="text-xs text-red-500 hover:underline">remove theme</button>
          </div>
          <input
            value={keywords.join(", ")}
            onChange={(e) =>
              setTaxonomy({ ...taxonomy, [theme]: e.target.value.split(",").map((k) => k.trim()).filter(Boolean) })}
            className={inputCls}
            placeholder="comma-separated keywords"
          />
        </div>
      ))}
      <div className="flex gap-2">
        <input value={newTheme} onChange={(e) => setNewTheme(e.target.value)}
               placeholder="new-theme-slug" className={inputCls} />
        <button
          onClick={() => {
            if (!newTheme.trim()) return;
            setTaxonomy({ ...taxonomy, [newTheme.trim()]: [] });
            setNewTheme("");
          }}
          className="whitespace-nowrap rounded-lg border border-indigo-300 px-4 text-sm text-indigo-700">
          + Add theme
        </button>
      </div>
    </div>
  );
}

export default function SettingsPage() {
  const toast = useToast();
  const [tab, setTab] = useState("LLM");
  const [s, setS] = useState(null);
  const [pendingSecrets, setPendingSecrets] = useState({});
  const [saving, setSaving] = useState(false);
  const [rebuilding, setRebuilding] = useState(false);
  const [llmCatalog, setLlmCatalog] = useState(null);

  useEffect(() => {
    api.getSettings().then(setS).catch((e) => toast(e.message));
  }, [toast]);

  // refetch the model catalog whenever provider/base_url change in the form
  const llmProvider = s?.llm?.provider;
  const llmBaseUrl = s?.llm?.base_url;
  useEffect(() => {
    if (!llmProvider) return;
    setLlmCatalog(null);
    const t = setTimeout(() => {
      const q = new URLSearchParams({ provider: llmProvider });
      if (llmBaseUrl) q.set("base_url", llmBaseUrl);
      fetch(`/api/settings/llm-models?${q}`)
        .then((r) => r.json())
        .then(setLlmCatalog)
        .catch(() => setLlmCatalog({ models: [], detail: "catalog unavailable" }));
    }, 400);
    return () => clearTimeout(t);
  }, [llmProvider, llmBaseUrl]);

  if (!s) return <div className="p-8 text-slate-400">Loading…</div>;

  const save = async () => {
    setSaving(true);
    try {
      const res = await api.saveSettings({
        config: {
          llm: s.llm, embedding: s.embedding, reranker: s.reranker, ocr: s.ocr,
          retrieval: s.retrieval, chunking: s.chunking, themes: s.themes,
        },
        ...(Object.keys(pendingSecrets).length ? { secrets: pendingSecrets } : {}),
      });
      setPendingSecrets({});
      setS(res);
      toast("Settings saved", "success");
      if (res.requires_reindex) {
        if (confirm("Changing embedding provider requires re-indexing all documents. Proceed?")) {
          setRebuilding(true);
          await fetch("/api/settings/rebuild-index", { method: "POST" });
          toast("Re-index started in background", "success");
          setRebuilding(false);
        }
      }
    } catch (e) {
      toast(e.message);
    } finally {
      setSaving(false);
    }
  };

  const setSecret = (group) => (value) =>
    setPendingSecrets((p) => ({ ...p, [group]: value }));

  return (
    <div className="p-8">
      <div className="mb-6 flex items-center justify-between">
        <h2 className="text-xl font-bold">Settings</h2>
        <button onClick={save} disabled={saving || rebuilding}
                className="rounded-lg bg-indigo-600 px-5 py-2 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50">
          {saving ? "Saving…" : "Save changes"}
        </button>
      </div>
      <div className="mb-6 flex gap-1 border-b border-slate-200">
        {TABS.map((t) => (
          <button key={t} onClick={() => setTab(t)}
                  className={`px-4 py-2 text-sm font-medium ${
                    tab === t ? "border-b-2 border-indigo-600 text-indigo-700" : "text-slate-500"}`}>
            {t}
          </button>
        ))}
      </div>

      {tab === "LLM" && (
        <ProviderTab group="llm" cfg={s.llm} setCfg={(v) => setS({ ...s, llm: v })}
          secrets={s.secrets} setSecret={setSecret("llm")} modelCatalog={llmCatalog}
          extra={
            <div className="grid grid-cols-2 gap-4">
              <Field label="Max tokens">
                <input type="number" value={s.llm.max_tokens}
                       onChange={(e) => setS({ ...s, llm: { ...s.llm, max_tokens: Number(e.target.value) } })}
                       className={inputCls} />
              </Field>
              <Field label="Temperature">
                <input type="number" step="0.1" min="0" max="1" value={s.llm.temperature}
                       onChange={(e) => setS({ ...s, llm: { ...s.llm, temperature: Number(e.target.value) } })}
                       className={inputCls} />
              </Field>
            </div>
          } />
      )}
      {tab === "Embeddings" && (
        <ProviderTab group="embedding" cfg={s.embedding}
          setCfg={(v) => setS({ ...s, embedding: v })}
          secrets={s.secrets} setSecret={setSecret("embedding")} />
      )}
      {tab === "Re-ranker" && (
        <ProviderTab group="reranker" cfg={s.reranker}
          setCfg={(v) => setS({ ...s, reranker: v })}
          secrets={s.secrets} setSecret={setSecret("reranker")} />
      )}
      {tab === "OCR" && (
        <ProviderTab group="ocr" cfg={s.ocr} setCfg={(v) => setS({ ...s, ocr: v })}
          secrets={s.secrets} setSecret={setSecret("ocr")} />
      )}
      {tab === "Search" && (
        <div className="grid max-w-lg grid-cols-2 gap-4">
          <Field label="Stage-1 candidates">
            <input type="number" value={s.retrieval.stage1_candidates}
                   onChange={(e) => setS({ ...s, retrieval: { ...s.retrieval, stage1_candidates: Number(e.target.value) } })}
                   className={inputCls} />
          </Field>
          <Field label="Top-K results">
            <input type="number" value={s.retrieval.top_k}
                   onChange={(e) => setS({ ...s, retrieval: { ...s.retrieval, top_k: Number(e.target.value) } })}
                   className={inputCls} />
          </Field>
          <Field label="Similarity threshold (0 = off)">
            <input type="number" step="0.05" value={s.retrieval.similarity_threshold}
                   onChange={(e) => setS({ ...s, retrieval: { ...s.retrieval, similarity_threshold: Number(e.target.value) } })}
                   className={inputCls} />
          </Field>
          <Field label="Use re-ranker">
            <select value={String(s.retrieval.use_reranker)}
                    onChange={(e) => setS({ ...s, retrieval: { ...s.retrieval, use_reranker: e.target.value === "true" } })}
                    className={inputCls}>
              <option value="true">yes</option>
              <option value="false">no</option>
            </select>
          </Field>
          <Field label="Chunk size (tokens)">
            <input type="number" value={s.chunking.chunk_size_tokens}
                   onChange={(e) => setS({ ...s, chunking: { ...s.chunking, chunk_size_tokens: Number(e.target.value) } })}
                   className={inputCls} />
          </Field>
          <Field label="Chunk overlap (tokens)">
            <input type="number" value={s.chunking.chunk_overlap_tokens}
                   onChange={(e) => setS({ ...s, chunking: { ...s.chunking, chunk_overlap_tokens: Number(e.target.value) } })}
                   className={inputCls} />
          </Field>
          <Field label="Respect heading boundaries">
            <select value={String(s.chunking.heading_boundary)}
                    onChange={(e) => setS({ ...s, chunking: { ...s.chunking, heading_boundary: e.target.value === "true" } })}
                    className={inputCls}>
              <option value="true">yes</option>
              <option value="false">no</option>
            </select>
          </Field>
        </div>
      )}
      {tab === "Themes" && (
        <ThemesTab
          taxonomy={s.themes.taxonomy}
          setTaxonomy={(t) => setS({ ...s, themes: { ...s.themes, taxonomy: t } })}
          minHits={s.themes.min_keyword_hits}
          setMinHits={(n) => setS({ ...s, themes: { ...s.themes, min_keyword_hits: n } })}
        />
      )}
    </div>
  );
}
