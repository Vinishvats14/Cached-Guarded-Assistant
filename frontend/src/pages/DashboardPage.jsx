import React from "react";
import {
  ArrowRight,
  FileText,
  Gauge,
  Plus,
  Search,
  Sparkles,
  Upload,
} from "lucide-react";

const HOW_IT_WORKS_STEPS = [
  {
    number: 1,
    title: "Upload Your Documents",
    description:
      "Add PDF, DOCX, or TXT files (up to 20 MB). The pipeline extracts text, splits it into chunks, and stores 384-dimensional embeddings in PostgreSQL with pgvector.",
  },
  {
    number: 2,
    title: "Mask PII & Check Semantic Cache",
    description:
      "Before calling retrieval or the LLM, emails, phone numbers, API keys, and IDs are masked into placeholders, then checked against the post-masking semantic cache.",
  },
  {
    number: 3,
    title: "Retrieve & Grade Relevance",
    description:
      "Top matching chunks are fetched using cosine similarity and graded for relevance so irrelevant context is filtered out before generation.",
  },
  {
    number: 4,
    title: "Grounded Answer or Safe Fallback",
    description:
      "Receive document-grounded answers with filename and page citations, or an honest fallback response when evidence is insufficient. Masked PII is restored locally in the final answer.",
  },
];

export default function DashboardPage({
  documents,
  documentsError,
  metrics,
  metricsError,
  onNavigate,
}) {
  const docCountDisplay =
    documentsError || !documents ? "—" : String(documents.length);
  const hitRateDisplay =
    metricsError || !metrics ? "—" : `${metrics.hit_rate_percent}%`;
  const cachedItemsText =
    metrics && !metricsError
      ? `Cache Hit Rate (${metrics.cached_items} cached)`
      : "Cache Hit Rate";

  return (
    <>
      <section className="hero-card">
        <div className="hero-text">
          <h1 className="hero-title">Knowledge Assistant</h1>
          <p className="hero-subtitle">
            Your reliability-first AI knowledge hub. Upload PDF, DOCX, or TXT
            documents and get grounded, cited answers protected by PII masking,
            semantic caching, and relevance grading.
          </p>
        </div>
        <button
          type="button"
          className="btn-primary"
          onClick={() => onNavigate("documents")}
        >
          <Plus size={17} strokeWidth={2.4} />
          Upload Document
        </button>
      </section>

      <section className="stats-grid">
        <div className="stat-card">
          <div className="stat-top">
            <span className="icon-circle blue">
              <FileText size={22} strokeWidth={1.9} />
            </span>
            <div>
              <div className="stat-value">{docCountDisplay}</div>
              <div className="stat-label">Uploaded Documents</div>
            </div>
          </div>
          <button
            type="button"
            className="stat-link"
            onClick={() => onNavigate("documents")}
          >
            View all documents <ArrowRight size={15} />
          </button>
        </div>

        <div className="stat-card">
          <div className="stat-top">
            <span className="icon-circle indigo">
              <Gauge size={22} strokeWidth={1.9} />
            </span>
            <div>
              <div className="stat-value">{hitRateDisplay}</div>
              <div className="stat-label">{cachedItemsText}</div>
            </div>
          </div>
          <button
            type="button"
            className="stat-link"
            onClick={() => onNavigate("metrics")}
          >
            View cache metrics <ArrowRight size={15} />
          </button>
        </div>
      </section>

      <section className="section-block">
        <h2 className="section-heading">Quick Actions</h2>
        <div className="actions-grid">
          <button
            type="button"
            className="action-card"
            onClick={() => onNavigate("documents")}
          >
            <span className="icon-circle blue">
              <Upload size={22} strokeWidth={1.9} />
            </span>
            <h3 className="action-title">Upload Documents</h3>
            <p className="action-desc">
              Add PDF, DOCX, or TXT files up to 20 MB to your repository
            </p>
          </button>

          <button
            type="button"
            className="action-card"
            onClick={() => onNavigate("chat")}
          >
            <span className="icon-circle purple">
              <Sparkles size={22} strokeWidth={1.9} />
            </span>
            <h3 className="action-title">Start Chatting</h3>
            <p className="action-desc">
              Ask questions and get cited answers with full observability
            </p>
          </button>

          <button
            type="button"
            className="action-card"
            onClick={() => onNavigate("metrics")}
          >
            <span className="icon-circle indigo">
              <Gauge size={22} strokeWidth={1.9} />
            </span>
            <h3 className="action-title">Cache Metrics</h3>
            <p className="action-desc">
              Inspect semantic cache hits, misses, and similarity threshold
            </p>
          </button>
        </div>
      </section>

      <section className="surface-card">
        <div className="surface-card-header">
          <h2 className="surface-card-title">
            <Search size={18} strokeWidth={2.1} color="#2b62ea" />
            How It Works
          </h2>
        </div>
        <div className="steps-list">
          {HOW_IT_WORKS_STEPS.map((step) => (
            <div key={step.number} className="step-row">
              <span className="step-number">{step.number}</span>
              <div>
                <h3 className="step-title">{step.title}</h3>
                <p className="step-desc">{step.description}</p>
              </div>
            </div>
          ))}
        </div>
      </section>
    </>
  );
}
