import { NavLink, Navigate, Route, Routes } from "react-router-dom";
import { ToastProvider } from "./Toast";
import { ChatProvider } from "./ChatStore";
import FoldersPage from "./pages/FoldersPage";
import ChatPage from "./pages/ChatPage";
import ReportsPage from "./pages/ReportsPage";
import SettingsPage from "./pages/SettingsPage";

const nav = [
  { to: "/folders", label: "Folders", icon: "📁" },
  { to: "/chat", label: "Chat", icon: "💬" },
  { to: "/reports", label: "Reports", icon: "📄" },
  { to: "/settings", label: "Settings", icon: "⚙️" },
];

export default function App() {
  return (
    <ToastProvider>
      <ChatProvider>
      <div className="flex h-screen bg-slate-100 text-slate-900">
        <aside className="flex w-56 flex-col border-r border-slate-200 bg-white">
          <div className="border-b border-slate-200 px-5 py-4">
            <h1 className="text-lg font-bold text-indigo-700">MeetingMind</h1>
            <p className="text-xs text-slate-500">Meeting Minutes Intelligence</p>
          </div>
          <nav className="flex-1 space-y-1 p-3">
            {nav.map((n) => (
              <NavLink
                key={n.to}
                to={n.to}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium ${
                    isActive
                      ? "bg-indigo-50 text-indigo-700"
                      : "text-slate-600 hover:bg-slate-50"
                  }`
                }
              >
                <span>{n.icon}</span>
                {n.label}
              </NavLink>
            ))}
          </nav>
          <div className="border-t border-slate-200 p-3 text-[11px] text-slate-400">
            v2.0 · RAG over meeting minutes
          </div>
        </aside>
        <main className="flex-1 overflow-y-auto">
          <Routes>
            <Route path="/" element={<Navigate to="/folders" replace />} />
            <Route path="/folders" element={<FoldersPage />} />
            <Route path="/chat" element={<ChatPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Routes>
        </main>
      </div>
      </ChatProvider>
    </ToastProvider>
  );
}
