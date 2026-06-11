async function request(path, options = {}) {
  const res = await fetch(path, {
    headers: { "content-type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || JSON.stringify(body);
    } catch {
      /* non-JSON error body */
    }
    const err = new Error(detail);
    err.status = res.status;
    throw err;
  }
  if (res.status === 204) return null;
  return res.json();
}

export const api = {
  health: () => request("/api/health"),

  listFolders: () => request("/api/folders"),
  createFolder: (name, description) =>
    request("/api/folders", { method: "POST", body: JSON.stringify({ name, description }) }),
  folderStatus: (slug) => request(`/api/folders/${slug}/status`),
  deleteFolder: (slug) => request(`/api/folders/${slug}`, { method: "DELETE" }),
  deleteDocument: (slug, docId) =>
    request(`/api/folders/${slug}/documents/${docId}`, { method: "DELETE" }),
  uploadFiles: (slug, files) => {
    const form = new FormData();
    for (const f of files) form.append("files", f);
    return fetch(`/api/folders/${slug}/upload`, { method: "POST", body: form }).then(
      async (res) => {
        if (!res.ok) throw new Error((await res.json()).detail || res.statusText);
        return res.json();
      },
    );
  },

  query: (payload) =>
    request("/api/query", { method: "POST", body: JSON.stringify(payload) }),

  // SSE stream of pipeline activity; calls onEvent({type, ...}) per event.
  queryStream: async (payload, onEvent) => {
    const res = await fetch("/api/query/stream", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      let detail = res.statusText;
      try {
        detail = (await res.json()).detail || detail;
      } catch { /* not json */ }
      const err = new Error(typeof detail === "string" ? detail : detail.message);
      err.status = res.status;
      throw err;
    }
    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buf = "";
    for (;;) {
      const { done, value } = await reader.read();
      if (done) break;
      buf += decoder.decode(value, { stream: true });
      const parts = buf.split("\n\n");
      buf = parts.pop();
      for (const part of parts) {
        const line = part.trim();
        if (line.startsWith("data: ")) onEvent(JSON.parse(line.slice(6)));
      }
    }
  },

  generateReport: (payload) =>
    request("/api/report", { method: "POST", body: JSON.stringify(payload) }),
  listReports: () => request("/api/reports"),

  getSettings: () => request("/api/settings"),
  saveSettings: (payload) =>
    request("/api/settings", { method: "POST", body: JSON.stringify(payload) }),
  testConnection: (group) =>
    request("/api/settings/test-connection", {
      method: "POST",
      body: JSON.stringify({ provider_group: group }),
    }),
};
