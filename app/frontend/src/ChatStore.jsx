import { createContext, useContext, useEffect, useState } from "react";

// Chat state lives above the router so switching tabs doesn't lose the
// conversation; mirrored to sessionStorage so a refresh keeps it too
// (PRD: history retained within the session).
const ChatContext = createContext(null);

function load(key, fallback) {
  try {
    const raw = sessionStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch {
    return fallback;
  }
}

export function ChatProvider({ children }) {
  const [messages, setMessages] = useState(() =>
    // a query interrupted by a refresh can never resolve — close it out
    load("mm.messages", []).map((m) =>
      m.pending ? { ...m, pending: false, text: "⚠️ Interrupted by page reload." } : m));
  const [selected, setSelected] = useState(() => load("mm.selected", []));
  const [activeSources, setActiveSources] = useState(() => load("mm.sources", []));
  const [input, setInput] = useState("");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [themeFilter, setThemeFilter] = useState("");

  useEffect(() => {
    try {
      sessionStorage.setItem("mm.messages", JSON.stringify(messages));
      sessionStorage.setItem("mm.selected", JSON.stringify(selected));
      sessionStorage.setItem("mm.sources", JSON.stringify(activeSources));
    } catch { /* storage full/unavailable — in-memory state still works */ }
  }, [messages, selected, activeSources]);

  const clearChat = () => {
    setMessages([]);
    setActiveSources([]);
  };

  return (
    <ChatContext.Provider
      value={{ messages, setMessages, selected, setSelected,
               activeSources, setActiveSources, input, setInput,
               dateFrom, setDateFrom, dateTo, setDateTo,
               themeFilter, setThemeFilter, clearChat }}
    >
      {children}
    </ChatContext.Provider>
  );
}

export function useChat() {
  return useContext(ChatContext);
}
