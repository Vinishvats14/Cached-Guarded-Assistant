import React from "react";
import { ChevronRight, Home, Menu } from "lucide-react";

const PAGE_LABELS = {
  dashboard: "Dashboard",
  documents: "Documents",
  chat: "Chat",
  metrics: "Cache Metrics",
};

export default function Breadcrumb({ activePage, onNavigate, onOpenMenu }) {
  return (
    <header className="topbar">
      <div className="topbar-left">
        <button
          type="button"
          className="mobile-menu-btn"
          onClick={onOpenMenu}
          aria-label="Open menu"
        >
          <Menu size={18} />
        </button>
        <nav className="breadcrumb" aria-label="Breadcrumb">
          <button
            type="button"
            className="breadcrumb-home"
            onClick={() => onNavigate("dashboard")}
            aria-label="Go to Dashboard"
          >
            <Home size={16} strokeWidth={1.9} />
          </button>
          <ChevronRight size={14} strokeWidth={2} />
          <span className="breadcrumb-current">
            {PAGE_LABELS[activePage] || "Dashboard"}
          </span>
        </nav>
      </div>
    </header>
  );
}
