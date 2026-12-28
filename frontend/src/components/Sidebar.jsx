import React from "react";
import { FileText, Gauge, MessageSquare, LayoutDashboard } from "lucide-react";

const NAV_ITEMS = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "documents", label: "Documents", icon: FileText },
  { id: "chat", label: "Chat", icon: MessageSquare },
  { id: "metrics", label: "Cache Metrics", icon: Gauge },
];

export default function Sidebar({ activePage, onNavigate, isOpen, onClose }) {
  return (
    <>
      <div
        className={`sidebar-backdrop ${isOpen ? "open" : ""}`}
        onClick={onClose}
        aria-hidden="true"
      />
      <aside className={`sidebar ${isOpen ? "open" : ""}`}>
        <button
          type="button"
          className="sidebar-brand"
          onClick={() => {
            onNavigate("dashboard");
            onClose();
          }}
        >
          <span className="brand-mark" aria-hidden="true">
            <span className="brand-dot red" />
            <span className="brand-dot blue" />
            <span className="brand-dot green" />
          </span>
          <span className="brand-title">RAG Web UI</span>
        </button>

        <nav className="sidebar-nav" aria-label="Main navigation">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
            <button
              key={id}
              type="button"
              className={`nav-item ${activePage === id ? "active" : ""}`}
              onClick={() => {
                onNavigate(id);
                onClose();
              }}
            >
              <Icon size={18} strokeWidth={1.9} />
              <span>{label}</span>
            </button>
          ))}
        </nav>
      </aside>
    </>
  );
}
