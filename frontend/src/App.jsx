import React, { useCallback, useEffect, useState } from "react";
import Sidebar from "./components/Sidebar.jsx";
import Breadcrumb from "./components/Breadcrumb.jsx";
import DashboardPage from "./pages/DashboardPage.jsx";
import DocumentsPage from "./pages/DocumentsPage.jsx";
import ChatPage from "./pages/ChatPage.jsx";
import MetricsPage from "./pages/MetricsPage.jsx";
import { fetchDocuments, fetchMetrics } from "./api.js";

export default function App() {
  const [activePage, setActivePage] = useState("dashboard");
  const [menuOpen, setMenuOpen] = useState(false);

  const [documents, setDocuments] = useState(null);
  const [documentsLoading, setDocumentsLoading] = useState(false);
  const [documentsError, setDocumentsError] = useState(null);

  const [metrics, setMetrics] = useState(null);
  const [metricsLoading, setMetricsLoading] = useState(false);
  const [metricsError, setMetricsError] = useState(null);

  const [chatMessages, setChatMessages] = useState([]);

  const loadDocuments = useCallback(async () => {
    setDocumentsLoading(true);
    setDocumentsError(null);
    try {
      const data = await fetchDocuments();
      setDocuments(Array.isArray(data) ? data : []);
    } catch (err) {
      setDocumentsError(err.message || "Unable to connect to backend.");
    } finally {
      setDocumentsLoading(false);
    }
  }, []);

  const loadMetrics = useCallback(async () => {
    setMetricsLoading(true);
    setMetricsError(null);
    try {
      const data = await fetchMetrics();
      setMetrics(data);
    } catch (err) {
      setMetricsError(err.message || "Unable to connect to backend.");
    } finally {
      setMetricsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDocuments();
    loadMetrics();
  }, [loadDocuments, loadMetrics]);

  return (
    <div className="app-shell">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
        isOpen={menuOpen}
        onClose={() => setMenuOpen(false)}
      />

      <div className="main-area">
        <Breadcrumb
          activePage={activePage}
          onNavigate={setActivePage}
          onOpenMenu={() => setMenuOpen(true)}
        />

        <main className="page-content">
          {activePage === "dashboard" && (
            <DashboardPage
              documents={documents}
              documentsError={documentsError}
              metrics={metrics}
              metricsError={metricsError}
              onNavigate={setActivePage}
            />
          )}

          {activePage === "documents" && (
            <DocumentsPage
              documents={documents}
              loading={documentsLoading}
              error={documentsError}
              onRefresh={loadDocuments}
            />
          )}

          {activePage === "chat" && (
            <ChatPage
              messages={chatMessages}
              setMessages={setChatMessages}
              onMetricsChanged={loadMetrics}
            />
          )}

          {activePage === "metrics" && (
            <MetricsPage
              metrics={metrics}
              loading={metricsLoading}
              error={metricsError}
              onRefresh={loadMetrics}
            />
          )}
        </main>
      </div>
    </div>
  );
}
