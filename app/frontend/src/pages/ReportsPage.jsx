import { useEffect, useState } from "react";
import ReactMarkdown from "react-markdown";
import { api } from "../lib/api";
import { useToast } from "../Toast";

export default function ReportsPage() {
  const toast = useToast();
  const [folders, setFolders] = useState([]);
  const [topic, setTopic] = useState("");
  const [selected, setSelected] = useState([]);
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [busy, setBusy] = useState(false);
  const [report, setReport] = useState(null);
  const [history, setHistory] = useState([]);

  const refreshHistory = () =>
    api.listReports().then(setHistory).catch(() => {});

  useEffect(() => {
    api.listFolders().then(setFolders).catch((e) => toast(e.message));
    refreshHistory();
  }, [toast]);

  const generate = async (e) => {
    e.preventDefault();
    if (!selected.length) return toast("Select at least one folder");
    setBusy(true);
    setReport(null);
    try {
      const payload = { topic, folder_slugs: selected };
      if (dateFrom || dateTo)
        payload.date_range = { date_from: dateFrom || null, date_to: dateTo || null };
      const r = await api.generateReport(payload);
      setReport(r);
      refreshHistory();
    } catch (err) {
      toast(err.message);
    } finally {
      setBusy(false);
    }
  };

  const download = (id, format) => {
    const a = document.createElement("a");
    a.href = `/api/reports/${id}?format=${format}`;
    a.download = "";
    a.click();
  };

  return (
    <div className="flex h-full">
      <div className="w-96 space-y-5 overflow-y-auto border-r border-slate-200 bg-white p-6">
        <h2 className="text-xl font-bold">Findings Report</h2>
        <form onSubmit={generate} className="space-y-3">
          <textarea
            value={topic}
            onChange={(e) => setTopic(e.target.value)}
            placeholder="Topic, e.g. sustainability goals across the last three years"
            required
            rows={3}
            className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          />
          <div className="rounded-lg border border-slate-200 p-2">
            <p className="mb-1 text-xs font-medium uppercase text-slate-400">Folders</p>
            {folders.map((f) => (
              <label key={f.slug} className="flex items-center gap-2 py-0.5 text-sm">
                <input
                  type="checkbox"
                  checked={selected.includes(f.slug)}
                  onChange={() =>
                    setSelected((s) =>
                      s.includes(f.slug) ? s.filter((x) => x !== f.slug) : [...s, f.slug],
                    )
                  }
                />
                {f.name}
              </label>
            ))}
          </div>
          <div className="flex gap-2 text-sm">
            <input type="date" value={dateFrom} onChange={(e) => setDateFrom(e.target.value)}
                   className="flex-1 rounded-lg border border-slate-300 px-2 py-1.5" />
            <input type="date" value={dateTo} onChange={(e) => setDateTo(e.target.value)}
                   className="flex-1 rounded-lg border border-slate-300 px-2 py-1.5" />
          </div>
          <button disabled={busy}
                  className="w-full rounded-lg bg-indigo-600 py-2.5 text-sm font-medium text-white hover:bg-indigo-700 disabled:opacity-50">
            {busy ? "Generating…" : "Generate report"}
          </button>
        </form>

        <div>
          <h3 className="mb-2 text-xs font-semibold uppercase text-slate-400">Past reports</h3>
          <div className="space-y-1">
            {history.map((h) => (
              <div key={h.report_id} className="flex items-center justify-between rounded-lg px-2 py-1.5 text-sm hover:bg-slate-50">
                <span className="truncate" title={h.title}>{h.title.replace("Findings Report — ", "")}</span>
                <span className="flex shrink-0 gap-2 text-xs">
                  <button onClick={() => download(h.report_id, "md")} className="text-indigo-600 hover:underline">md</button>
                  <button onClick={() => download(h.report_id, "pdf")} className="text-indigo-600 hover:underline">pdf</button>
                </span>
              </div>
            ))}
            {!history.length && <p className="text-xs text-slate-400">None yet.</p>}
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto p-8">
        {report ? (
          <div>
            <div className="mb-4 flex gap-2">
              <button onClick={() => download(report.report_id, "md")}
                      className="rounded-lg border border-indigo-300 px-3 py-1.5 text-sm text-indigo-700 hover:bg-indigo-50">
                ⬇ Markdown
              </button>
              <button onClick={() => download(report.report_id, "pdf")}
                      className="rounded-lg border border-indigo-300 px-3 py-1.5 text-sm text-indigo-700 hover:bg-indigo-50"
                      title="PDF export requires the Docker deployment (weasyprint)">
                ⬇ PDF
              </button>
            </div>
            <article className="prose prose-sm prose-slate max-w-3xl rounded-xl bg-white p-8 shadow-sm
                                prose-headings:text-indigo-900 prose-h1:text-xl prose-h2:mt-6 prose-h2:text-lg">
              <ReactMarkdown>{report.report_md}</ReactMarkdown>
            </article>
          </div>
        ) : (
          <div className="mt-24 text-center text-slate-400">
            {busy ? "Retrieving passages and assembling the report…"
                  : "Generated report preview appears here."}
          </div>
        )}
      </div>
    </div>
  );
}
