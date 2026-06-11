import { useEffect, useRef, useState } from "react";
import { api } from "../lib/api";
import { useToast } from "../Toast";
import { useChat } from "../ChatStore";

const FILE_ICON = { docx: "📝", pdf: "📕", pptx: "📊" };

function FolderSelector({ folders, selected, setSelected }) {
  const [open, setOpen] = useState(false);
  const ref = useRef();
  useEffect(() => {
    const close = (e) => { if (!ref.current?.contains(e.target)) setOpen(false); };
    document.addEventListener("mousedown", close);
    return () => document.removeEventListener("mousedown", close);
  }, []);

  const toggle = (slug) =>
    setSelected((s) => (s.includes(slug) ? s.filter((x) => x !== slug) : [...s, slug]));

  return (
    <div ref={ref} className="relative">
      <button
        onClick={() => setOpen((o) => !o)}
        className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm"
      >
        {selected.length
          ? `${selected.length} folder${selected.length > 1 ? "s" : ""} selected`
          : "Select Knowledge Folders…"}{" "}
        ▾
      </button>
      {open && (
        <div className="absolute z-20 mt-1 w-72 rounded-lg border border-slate-200 bg-white p-2 shadow-lg">
          <button
            onClick={() =>
              setSelected(selected.length === folders.length ? [] : folders.map((f) => f.slug))
            }
            className="mb-1 w-full rounded px-2 py-1 text-left text-xs font-medium text-indigo-600 hover:bg-indigo-50"
          >
            {selected.length === folders.length ? "Clear all" : "Select All"}
          </button>
          {folders.map((f) => (
            <label key={f.slug} className="flex cursor-pointer items-center gap-2 rounded px-2 py-1 text-sm hover:bg-slate-50">
              <input
                type="checkbox"
                checked={selected.includes(f.slug)}
                onChange={() => toggle(f.slug)}
              />
              <span className="flex-1">{f.name}</span>
              <span className="text-xs text-slate-400">{f.indexed_count} docs</span>
            </label>
          ))}
        </div>
      )}
    </div>
  );
}

function AnswerText({ text, onCite }) {
  // split on [n] markers, render them as clickable chips
  const parts = text.split(/(\[\d+\])/g);
  return (
    <div className="whitespace-pre-wrap text-sm leading-relaxed">
      {parts.map((p, i) => {
        const m = p.match(/^\[(\d+)\]$/);
        if (!m) return <span key={i}>{p}</span>;
        return (
          <button
            key={i}
            onClick={() => onCite(Number(m[1]))}
            className="mx-0.5 rounded bg-indigo-100 px-1.5 text-xs font-semibold text-indigo-700 hover:bg-indigo-200"
          >
            {m[1]}
          </button>
        );
      })}
    </div>
  );
}

function CitationCard({ s, highlighted, innerRef }) {
  return (
    <div
      ref={innerRef}
      className={`rounded-lg border p-3 text-xs transition ${
        highlighted ? "border-indigo-400 bg-indigo-50" : "border-slate-200 bg-white"
      }`}
    >
      <div className="flex items-center gap-1 font-semibold">
        <span>{FILE_ICON[s.file_type] || "📄"}</span>
        <span className="rounded bg-slate-100 px-1">[{s.n}]</span>
        <span className="truncate">{s.source_file}</span>
      </div>
      <div className="mt-1 text-slate-500">
        {s.meeting_title && <div>{s.meeting_title}</div>}
        <div>
          {s.meeting_date || "date unknown"}
          {s.agenda_item && <> · §{s.agenda_item}</>}
          {s.page_number && <> · page {s.page_number}</>}
          {s.slide_number && <> · slide {s.slide_number}</>}
        </div>
      </div>
      <blockquote className="mt-2 max-h-32 overflow-y-auto border-l-2 border-indigo-200 pl-2 italic text-slate-600">
        {s.excerpt}
      </blockquote>
    </div>
  );
}

export default function ChatPage() {
  const toast = useToast();
  const { messages, setMessages, selected, setSelected,
          activeSources, setActiveSources, input, setInput,
          dateFrom, setDateFrom, dateTo, setDateTo,
          themeFilter, setThemeFilter, clearChat } = useChat();
  const [folders, setFolders] = useState([]);
  const [busy, setBusy] = useState(false);
  const [highlight, setHighlight] = useState(null);
  const [showFilters, setShowFilters] = useState(false);
  const bottomRef = useRef();
  const citeRefs = useRef({});

  useEffect(() => {
    api.listFolders().then(setFolders).catch((e) => toast(e.message));
  }, [toast]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const describeEvent = (ev) => {
    switch (ev.type) {
      case "start": {
        const lines = [
          ev.mode === "llm"
            ? `Model: ${ev.llm_provider} · ${ev.llm_model}`
            : "Model: none — extractive mode (passages only)",
          `Embeddings: ${ev.embedding_model}`,
        ];
        if (ev.reranker) lines.push(`Re-ranker: ${ev.reranker}`);
        lines.push(`Scope: ${ev.folders.length} folder(s)`);
        return lines;
      }
      case "embedding":
        return ["Embedding your question…"];
      case "dense_search":
        return [`Dense search over ${ev.index_chunks} chunks for top ${ev.candidates_requested} candidates…`];
      case "dense_results": {
        const files = [...new Set(ev.items.map((i) => i.source_file))];
        return [
          `Found ${ev.items.length} candidate passages in ${files.length} document(s):`,
          ...files.slice(0, 6).map((f) => `  · ${f}`),
          ...(files.length > 6 ? [`  · …and ${files.length - 6} more`] : []),
        ];
      }
      case "rerank":
        return [`Re-ranking ${ev.candidates} candidates (cross-encoder: ${ev.model})…`];
      case "selected":
        return [
          `Top ${ev.items.length} passages after re-ranking:`,
          ...ev.items.map((i, idx) =>
            `  ${idx + 1}. ${i.source_file}${i.meeting_date ? ` (${i.meeting_date})` : ""} — score ${i.score}`),
        ];
      case "synthesis":
        return [`Synthesising answer from ${ev.passages} passages with ${ev.model}…`];
      case "empty_index":
        return ["Index is empty for this scope."];
      default:
        return [];
    }
  };

  const send = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    if (!selected.length) {
      toast("Select at least one Knowledge Folder first");
      return;
    }
    const question = input.trim();
    setMessages((m) => [...m, { role: "user", text: question },
                        { role: "assistant", pending: true, activity: [], text: "" }]);
    setInput("");
    setBusy(true);

    const patchLast = (patch) =>
      setMessages((m) => {
        const out = [...m];
        out[out.length - 1] = { ...out[out.length - 1], ...patch };
        return out;
      });
    const appendActivity = (lines) =>
      setMessages((m) => {
        const out = [...m];
        const last = out[out.length - 1];
        out[out.length - 1] = { ...last, activity: [...last.activity, ...lines] };
        return out;
      });

    try {
      const filters = {};
      if (dateFrom) filters.date_from = dateFrom;
      if (dateTo) filters.date_to = dateTo;
      if (themeFilter) filters.themes = [themeFilter];
      await api.queryStream(
        {
          question,
          folder_slugs: selected,
          ...(Object.keys(filters).length ? { filters } : {}),
        },
        (ev) => {
          if (ev.type === "final") {
            patchLast({ pending: false, text: ev.answer, sources: ev.sources,
                        warnings: ev.warnings, latency_ms: ev.latency_ms });
            setActiveSources(ev.sources);
          } else if (ev.type === "error") {
            const note = ev.rebuild_required
              ? "Index rebuild required (embedding model changed). Go to Settings."
              : ev.detail;
            patchLast({ pending: false, text: `⚠️ ${note}`, sources: [] });
          } else {
            appendActivity(describeEvent(ev));
          }
        },
      );
    } catch (err) {
      patchLast({ pending: false, sources: [],
                  text: `⚠️ ${err.status === 409
                    ? "Index rebuild required (embedding model changed). Go to Settings."
                    : err.message}` });
    } finally {
      setBusy(false);
    }
  };

  const exportChat = () => {
    const text = messages
      .map((m) => `${m.role === "user" ? "You" : "MeetingMind"}:\n${m.text}\n`)
      .join("\n----------------\n\n");
    const blob = new Blob([text], { type: "text/plain" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = "meetingmind-chat.txt";
    a.click();
  };

  const jumpToCite = (n) => {
    setHighlight(n);
    citeRefs.current[n]?.scrollIntoView({ behavior: "smooth", block: "center" });
    setTimeout(() => setHighlight(null), 2000);
  };

  const allThemes = [...new Set(folders.flatMap((f) => f.themes || []))];

  return (
    <div className="flex h-full">
      <div className="flex flex-1 flex-col">
        <div className="flex items-center gap-3 border-b border-slate-200 bg-white px-6 py-3">
          <FolderSelector folders={folders} selected={selected} setSelected={setSelected} />
          <button
            onClick={() => setShowFilters((s) => !s)}
            className={`rounded-lg border px-3 py-2 text-sm ${showFilters ? "border-indigo-300 bg-indigo-50 text-indigo-700" : "border-slate-300 bg-white"}`}
          >
            Filters
          </button>
          <div className="flex-1" />
          {messages.length > 0 && (
            <>
              <button onClick={exportChat} className="text-sm text-indigo-600 hover:underline">
                Export chat
              </button>
              <button
                onClick={() => { if (confirm("Clear the conversation?")) clearChat(); }}
                className="text-sm text-slate-400 hover:text-red-500 hover:underline"
              >
                Clear
              </button>
            </>
          )}
        </div>
        {showFilters && (
          <div className="flex items-center gap-3 border-b border-slate-200 bg-slate-50 px-6 py-2 text-sm">
            <label>From <input type="date" value={dateFrom} onChange={(e) => setDateFrom(e.target.value)} className="rounded border border-slate-300 px-2 py-1" /></label>
            <label>To <input type="date" value={dateTo} onChange={(e) => setDateTo(e.target.value)} className="rounded border border-slate-300 px-2 py-1" /></label>
            <label>Theme{" "}
              <select value={themeFilter} onChange={(e) => setThemeFilter(e.target.value)} className="rounded border border-slate-300 px-2 py-1">
                <option value="">any</option>
                {allThemes.map((t) => <option key={t}>{t}</option>)}
              </select>
            </label>
          </div>
        )}

        <div className="flex-1 space-y-4 overflow-y-auto p-6">
          {!messages.length && (
            <div className="mt-20 text-center text-slate-400">
              <p className="text-3xl">💬</p>
              <p className="mt-2">Select folders above, then ask e.g.</p>
              <button
                onClick={() => setInput("What has been discussed regarding sustainability goals?")}
                className="mt-1 text-indigo-500 hover:underline"
              >
                “What has been discussed regarding sustainability goals?”
              </button>
            </div>
          )}
          {messages.map((m, i) => (
            <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
              <div
                className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                  m.role === "user" ? "bg-indigo-600 text-white" : "bg-white shadow-sm"
                }`}
              >
                {m.role === "assistant" && m.pending && (
                  <div className="font-mono text-[11px] leading-relaxed text-slate-500">
                    {m.activity.map((line, j) => (
                      <div key={j} className={j === m.activity.length - 1 ? "text-indigo-600" : ""}>
                        {line}
                      </div>
                    ))}
                    <div className="mt-1 animate-pulse text-indigo-500">▋</div>
                  </div>
                )}
                {m.role === "assistant" && !m.pending && m.activity?.length > 0 && (
                  <details className="mb-2 text-[11px] text-slate-400">
                    <summary className="cursor-pointer select-none hover:text-slate-600">
                      Activity ({m.latency_ms ? `${(m.latency_ms / 1000).toFixed(1)}s` : "details"})
                    </summary>
                    <div className="mt-1 border-l-2 border-slate-200 pl-2 font-mono leading-relaxed">
                      {m.activity.map((line, j) => <div key={j}>{line}</div>)}
                    </div>
                  </details>
                )}
                {m.role === "assistant"
                  ? (!m.pending && <AnswerText text={m.text} onCite={jumpToCite} />)
                  : <div className="text-sm">{m.text}</div>}
                {m.warnings?.length > 0 && (
                  <div className="mt-2 text-xs text-amber-600">{m.warnings.join(" · ")}</div>
                )}
              </div>
            </div>
          ))}
          <div ref={bottomRef} />
        </div>

        <form onSubmit={send} className="flex gap-2 border-t border-slate-200 bg-white p-4">
          <input
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="Ask about your meeting minutes…"
            className="flex-1 rounded-xl border border-slate-300 px-4 py-2.5 text-sm focus:border-indigo-400 focus:outline-none"
          />
          <button
            disabled={busy}
            className="rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50"
          >
            Send
          </button>
        </form>
      </div>

      <aside className="w-80 overflow-y-auto border-l border-slate-200 bg-slate-50 p-4">
        <h3 className="mb-3 text-xs font-semibold uppercase text-slate-400">Sources</h3>
        <div className="space-y-3">
          {activeSources.map((s) => (
            <CitationCard
              key={s.n}
              s={s}
              highlighted={highlight === s.n}
              innerRef={(el) => (citeRefs.current[s.n] = el)}
            />
          ))}
          {!activeSources.length && (
            <p className="text-xs text-slate-400">Citations for the latest answer appear here.</p>
          )}
        </div>
      </aside>
    </div>
  );
}
