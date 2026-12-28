import React from "react";
import {
  AlertCircle,
  CheckCircle2,
  Database,
  Gauge,
  Loader2,
  RefreshCw,
  SlidersHorizontal,
  XCircle,
} from "lucide-react";

export default function MetricsPage({ metrics, loading, error, onRefresh }) {
  const totalLookups = metrics ? (metrics.hits || 0) + (metrics.misses || 0) : 0;
  const hitWidth =
    totalLookups > 0 ? ((metrics.hits || 0) / totalLookups) * 100 : 0;
  const missWidth =
    totalLookups > 0 ? ((metrics.misses || 0) / totalLookups) * 100 : 0;

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Cache Metrics</h1>
          <p className="page-subtitle">
            Live statistics from the in-memory post-masking semantic cache (
            <code>GET /metrics</code>).
          </p>
        </div>
        <button
          type="button"
          className="btn-secondary"
          onClick={onRefresh}
          disabled={loading}
        >
          <RefreshCw size={15} className={loading ? "spin" : ""} />
          Refresh
        </button>
      </div>

      {error ? (
        <div className="status-banner error">
          <div className="banner-left">
            <AlertCircle size={18} />
            <span>Could not load cache metrics: {error}</span>
          </div>
        </div>
      ) : loading && !metrics ? (
        <section className="surface-card">
          <div className="empty-state">
            <Loader2 size={24} className="spin" color="#2b62ea" />
            <p>Loading metrics…</p>
          </div>
        </section>
      ) : (
        metrics && (
          <>
            <section className="stats-grid four">
              <div className="stat-card">
                <div className="stat-top">
                  <span className="icon-circle sm blue">
                    <Database size={19} />
                  </span>
                  <div>
                    <div className="stat-value">{metrics.cached_items}</div>
                    <div className="stat-label">Cached Items</div>
                  </div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-top">
                  <span className="icon-circle sm green">
                    <CheckCircle2 size={19} />
                  </span>
                  <div>
                    <div className="stat-value">{metrics.hits}</div>
                    <div className="stat-label">Cache Hits</div>
                  </div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-top">
                  <span className="icon-circle sm amber">
                    <XCircle size={19} />
                  </span>
                  <div>
                    <div className="stat-value">{metrics.misses}</div>
                    <div className="stat-label">Cache Misses</div>
                  </div>
                </div>
              </div>

              <div className="stat-card">
                <div className="stat-top">
                  <span className="icon-circle sm indigo">
                    <Gauge size={19} />
                  </span>
                  <div>
                    <div className="stat-value">
                      {metrics.hit_rate_percent}%
                    </div>
                    <div className="stat-label">Hit Rate</div>
                  </div>
                </div>
              </div>
            </section>

            <section className="surface-card">
              <div className="surface-card-header">
                <h2 className="surface-card-title">
                  <Gauge size={18} color="#2b62ea" />
                  Hit vs Miss Distribution
                </h2>
                <span className="badge blue">
                  {totalLookups} total {totalLookups === 1 ? "lookup" : "lookups"}
                </span>
              </div>

              <div className="ratio-bar" aria-label="Cache hit and miss ratio">
                <div className="ratio-hits" style={{ width: `${hitWidth}%` }} />
                <div
                  className="ratio-misses"
                  style={{ width: `${missWidth}%` }}
                />
              </div>

              <div className="ratio-legend">
                <span>
                  <span className="legend-dot hits" />
                  Hits: <strong>{metrics.hits}</strong>
                </span>
                <span>
                  <span className="legend-dot misses" />
                  Misses: <strong>{metrics.misses}</strong>
                </span>
              </div>
            </section>

            <section className="surface-card">
              <div className="threshold-row">
                <div>
                  <h2 className="surface-card-title" style={{ marginBottom: 6 }}>
                    <SlidersHorizontal size={18} color="#2b62ea" />
                    Similarity Threshold
                  </h2>
                  <p className="page-subtitle">
                    Incoming sanitized queries must score at or above this
                    cosine similarity to reuse a cached answer.
                  </p>
                </div>
                <div className="threshold-value">
                  {metrics.similarity_threshold}
                </div>
              </div>
            </section>
          </>
        )
      )}
    </>
  );
}
