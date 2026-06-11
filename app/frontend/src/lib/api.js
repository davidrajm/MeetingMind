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
