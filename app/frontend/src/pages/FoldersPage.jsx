import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../lib/api";
import { useToast } from "../Toast";

const TYPE_BADGE = {
  docx: "bg-blue-100 text-blue-700",
  pdf: "bg-red-100 text-red-700",
  pptx: "bg-amber-100 text-amber-700",
};

const STATUS_CHIP = {
  Pending: "bg-slate-100 text-slate-600",
  Processing: "bg-amber-100 text-amber-700 animate-pulse",
  Indexed: "bg-emerald-100 text-emerald-700",
  Error: "bg-red-100 text-red-700",
};

function CreateFolderDialog({ onClose, onCreated }) {
  const toast = useToast();
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const slug = name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

  const submit = async (e) => {
    e.preventDefault();
    try {
      const folder = await api.createFolder(name, description);
      onCreated(folder);
      onClose();
    } catch (err) {
      toast(err.message);
    }
  };

  return (
    <div className="fixed inset-0 z-40 flex items-center justify-center bg-black/30">
      <form onSubmit={submit} className="w-96 rounded-xl bg-white p-6 shadow-xl">
        <h3 className="mb-4 text-lg font-semibold">New Knowledge Folder</h3>
        <label className="mb-1 block text-sm font-medium">Name</label>
        <input
          autoFocus
          value={name}
          onChange={(e) => setName(e.target.value)}
          className="mb-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          placeholder="IQAC Minutes 2025"
          required
        />
        {slug && <p className="mb-3 text-xs text-slate-400">slug: {slug}</p>}
        <label className="mb-1 block text-sm font-medium">Description (optional)</label>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          className="mb-4 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
          rows={2}
        />
        <div className="flex justify-end gap-2">
          <button type="button" onClick={onClose} className="rounded-lg px-4 py-2 text-sm text-slate-600 hover:bg-slate-100">
            Cancel
          </button>
          <button type="submit" className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700">
            Create
          </button>
        </div>
      </form>
    </div>
  );
}

function UploadDropzone({ slug, onUploaded }) {
  const toast = useToast();
  const inputRef = useRef();
  const [dragging, setDragging] = useState(false);
  const [busy, setBusy] = useState(false);

  const handleFiles = async (fileList) => {
    const files = [...fileList];
    const bad = files.filter((f) => !/\.(docx|pdf|pptx)$/i.test(f.name));
    if (bad.length) {
      toast(`Unsupported type: ${bad.map((b) => b.name).join(", ")} — only .docx, .pdf, .pptx`);
    }
    const good = files.filter((f) => /\.(docx|pdf|pptx)$/i.test(f.name));
    if (!good.length) return;
    setBusy(true);
    try {
      const res = await api.uploadFiles(slug, good);
      const skipped = (res.results || []).filter((r) => r.status === "skipped");
      if (skipped.length) toast(`${skipped.length} file(s) already indexed`, "success");
      onUploaded();
    } catch (err) {
      toast(err.message);
    } finally {
      setBusy(false);
    }
  };

  return (
    <div
      onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => { e.preventDefault(); setDragging(false); handleFiles(e.dataTransfer.files); }}
      onClick={() => inputRef.current?.click()}
      className={`cursor-pointer rounded-xl border-2 border-dashed p-6 text-center text-sm ${
        dragging ? "border-indigo-400 bg-indigo-50" : "border-slate-300 bg-white"
      }`}
    >
      <input
        ref={inputRef}
        type="file"
        multiple
        accept=".docx,.pdf,.pptx"
        className="hidden"
        onChange={(e) => handleFiles(e.target.files)}
      />
      {busy ? "Uploading…" : "Drop .docx / .pdf / .pptx here, or click to browse"}
    </div>
  );
}

function FolderDetail({ slug, onBack, onDeleted }) {
  const toast = useToast();
  const [status, setStatus] = useState(null);

  const refresh = useCallback(() => {
    api.folderStatus(slug).then(setStatus).catch((e) => toast(e.message));
  }, [slug, toast]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  // poll while anything is pending/processing
  useEffect(() => {
    const hasActive = status?.documents?.some((d) =>
      ["Pending", "Processing"].includes(d.status),
    );
    if (!hasActive) return;
    const t = setInterval(refresh, 2500);
    return () => clearInterval(t);
  }, [status, refresh]);

  if (!status) return <div className="p-8 text-slate-400">Loading…</div>;
  const kc = status.knowledge_check;

  return (
    <div className="space-y-5 p-8">
      <button onClick={onBack} className="text-sm text-indigo-600 hover:underline">
        ← All folders
      </button>
      <div className="flex items-start justify-between">
        <div>
          <h2 className="text-xl font-bold">{status.name}</h2>
          <p className="text-sm text-slate-500">{status.description}</p>
        </div>
        <button
          onClick={async () => {
            if (!confirm(`Delete folder "${status.name}" and ALL its documents, markdown, metadata and index entries?`)) return;
            await api.deleteFolder(slug).catch((e) => toast(e.message));
            onDeleted();
          }}
          className="rounded-lg border border-red-200 px-3 py-1.5 text-sm text-red-600 hover:bg-red-50"
        >
          Delete folder
        </button>
      </div>

      <div className="grid grid-cols-4 gap-4">
        <Stat label="Documents" value={kc.document_count} />
        <Stat label="Date range" value={kc.date_range ? `${kc.date_range.from} → ${kc.date_range.to}` : "—"} />
        <Stat label="Last indexed" value={kc.last_indexed_at ? new Date(kc.last_indexed_at).toLocaleString() : "—"} />
        <div className="rounded-xl bg-white p-4 shadow-sm">
          <div className="text-xs uppercase text-slate-400">Themes</div>
          <div className="mt-1 flex flex-wrap gap-1">
            {kc.themes.length ? kc.themes.map((t) => (
              <span key={t} className="rounded-full bg-indigo-50 px-2 py-0.5 text-xs text-indigo-700">{t}</span>
            )) : <span className="text-sm text-slate-400">—</span>}
          </div>
        </div>
      </div>

      <UploadDropzone slug={slug} onUploaded={refresh} />

      <div className="overflow-hidden rounded-xl bg-white shadow-sm">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-left text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-2">Document</th>
              <th className="px-4 py-2">Type</th>
              <th className="px-4 py-2">Meeting date</th>
              <th className="px-4 py-2">Pages/Slides</th>
              <th className="px-4 py-2">Status</th>
              <th className="px-4 py-2" />
            </tr>
          </thead>
          <tbody>
            {status.documents.map((d) => (
              <tr key={d.doc_id} className="border-t border-slate-100">
                <td className="px-4 py-2">
                  {d.name}
                  {d.warnings?.length > 0 && (
                    <span title={d.warnings.join("\n")} className="ml-1 cursor-help">⚠️</span>
                  )}
                </td>
                <td className="px-4 py-2">
                  <span className={`rounded px-2 py-0.5 text-xs font-medium ${TYPE_BADGE[d.file_type] || ""}`}>
                    {d.file_type}
                  </span>
                </td>
                <td className="px-4 py-2">{d.meeting_date || "—"}</td>
                <td className="px-4 py-2">{d.page_count ?? d.slide_count ?? "—"}</td>
                <td className="px-4 py-2">
                  <span title={d.error || ""} className={`rounded-full px-2 py-0.5 text-xs font-medium ${STATUS_CHIP[d.status] || ""}`}>
                    {d.status}
                  </span>
                </td>
                <td className="px-4 py-2 text-right">
                  <button
                    onClick={async () => {
                      if (!confirm(`Delete "${d.name}" (source, markdown, metadata and index entries)?`)) return;
                      await api.deleteDocument(slug, d.doc_id).catch((e) => toast(e.message));
                      refresh();
                    }}
                    className="text-xs text-red-500 hover:underline"
                  >
                    delete
                  </button>
                </td>
              </tr>
            ))}
            {!status.documents.length && (
              <tr><td colSpan={6} className="px-4 py-8 text-center text-slate-400">No documents yet — drop some files above.</td></tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function Stat({ label, value }) {
  return (
    <div className="rounded-xl bg-white p-4 shadow-sm">
      <div className="text-xs uppercase text-slate-400">{label}</div>
      <div className="mt-1 text-sm font-semibold">{value}</div>
    </div>
  );
}

export default function FoldersPage() {
  const toast = useToast();
  const [folders, setFolders] = useState([]);
  const [creating, setCreating] = useState(false);
  const [selected, setSelected] = useState(null);

  const refresh = useCallback(() => {
    api.listFolders().then(setFolders).catch((e) => toast(e.message));
  }, [toast]);

  useEffect(() => {
    refresh();
  }, [refresh]);

  if (selected) {
    return (
      <FolderDetail
        slug={selected}
        onBack={() => { setSelected(null); refresh(); }}
        onDeleted={() => { setSelected(null); refresh(); }}
      />
    );
  }

  return (
    <div className="p-8">
      <div className="mb-6 flex items-center justify-between">
        <h2 className="text-xl font-bold">Knowledge Folders</h2>
        <button
          onClick={() => setCreating(true)}
          className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-medium text-white hover:bg-indigo-700"
        >
          + New folder
        </button>
      </div>
      <div className="grid grid-cols-3 gap-4">
        {folders.map((f) => (
          <button
            key={f.slug}
            onClick={() => setSelected(f.slug)}
            className="rounded-xl bg-white p-5 text-left shadow-sm transition hover:shadow-md"
          >
            <div className="text-2xl">📁</div>
            <div className="mt-2 font-semibold">{f.name}</div>
            <div className="text-xs text-slate-500">{f.description || " "}</div>
            <div className="mt-3 text-xs text-slate-400">
              {f.document_count} docs · {f.indexed_count} indexed
            </div>
          </button>
        ))}
        {!folders.length && (
          <div className="col-span-3 rounded-xl border-2 border-dashed border-slate-200 p-10 text-center text-slate-400">
            No folders yet. Create one to start uploading meeting minutes.
          </div>
        )}
      </div>
      {creating && (
        <CreateFolderDialog onClose={() => setCreating(false)} onCreated={refresh} />
      )}
    </div>
  );
}
