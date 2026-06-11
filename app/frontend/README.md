# MeetingMind Frontend (React + Vite + Tailwind)

```bash
npm install
npm run dev     # :5173, proxies /api → localhost:8000
npm run build   # emits dist/ (served by nginx in Docker)
```

Views: `pages/FoldersPage` (folder manager, drag-drop upload, status polling,
knowledge-check card) · `pages/ChatPage` (multi-folder selector, filters,
citation sidebar with clickable [n] markers) · `pages/ReportsPage` (generate /
preview / download findings reports) · `pages/SettingsPage` (provider tabs,
masked secrets, test-connection, theme taxonomy editor).

`src/lib/api.js` wraps every backend endpoint; errors surface via the global
toast provider (`src/Toast.jsx`).
