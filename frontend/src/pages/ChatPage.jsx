import React, { useEffect, useRef, useState } from "react";
import {
  ChevronDown,
  ChevronUp,
  FileText,
  Info,
  Loader2,
  Send,
  Sparkles,
  Trash2,
} from "lucide-react";
import { askAssistant } from "../api.js";

function AssistantMessage({ message }) {
  const [showObs, setShowObs] = useState(false);
  const obs = message.observability;
  const sources = message.sources || [];

  return (
    <div className="msg-row assistant">
      <div className="msg-card-assistant">
        <p className={`msg-answer ${message.isError ? "msg-error" : ""}`}>
          {message.content}
        </p>

        {!message.isError && sources.length > 0 && (
          <div className="sources-row">
            <span className="meta-label">Sources</span>
            <div className="sources-list">
              {sources.map((src, idx) => (
                <span
                  key={`${src.document_id}-${src.page_number ?? "na"}-${idx}`}
                  className="source-chip"
                >
                  <FileText size={13} />
                  <span>{src.filename}</span>
                  {src.page_number != null && <span>· p.{src.page_number}</span>}
                </span>
              ))}
            </div>
          </div>
        )}

        {!message.isError && obs && (
          <>
            <button
              type="button"
              className="obs-toggle"
              onClick={() => setShowObs((prev) => !prev)}
            >
              {showObs ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
              <span>
                Observability · {obs.latency_ms ?? 0} ms
                {obs.cache_hit ? " · Cache Hit" : ""}
                {obs.fallback_used ? " · Fallback" : ""}
              </span>
            </button>

            {showObs && (
              <div className="obs-panel">
                <div className="obs-grid">
                  <div className="obs-item">
                    <span className="obs-key">Latency</span>
                    <span className="obs-val">{obs.latency_ms} ms</span>
                  </div>
                  <div className="obs-item">
                    <span className="obs-key">Cache Hit</span>
                    <span className="obs-val">
                      {obs.cache_hit ? "Yes" : "No"} (sim:{" "}
                      {obs.cache_similarity})
                    </span>
                  </div>
                  <div className="obs-item">
                    <span className="obs-key">Fallback Used</span>
                    <span className="obs-val">
                      {obs.fallback_used ? "Yes" : "No"}
                    </span>
                  </div>
                  <div className="obs-item">
                    <span className="obs-key">PII Masked</span>
                    <span className="obs-val">{obs.pii_masked_count}</span>
                  </div>
                  <div className="obs-item">
                    <span className="obs-key">Relevant Chunks</span>
                    <span className="obs-val">{obs.relevant_chunks_count}</span>
                  </div>
                </div>

                {obs.sanitized_query_used && (
                  <div className="obs-item">
                    <span className="obs-key">Sanitized Query</span>
                    <div className="obs-sanitized">
                      {obs.sanitized_query_used}
                    </div>
                  </div>
                )}

                {Array.isArray(obs.steps_executed) &&
                  obs.steps_executed.length > 0 && (
                    <div className="obs-item">
                      <span className="obs-key">Steps Executed</span>
                      <div className="steps-pills">
                        {obs.steps_executed.map((step, i) => (
                          <span key={`${step}-${i}`} className="step-pill">
                            {step}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
}

export default function ChatPage({ messages, setMessages, onMetricsChanged }) {
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  async function handleSubmit(event) {
    event.preventDefault();
    const query = input.trim();
    if (!query || sending) return;

    const userMsg = {
      id: `u-${Date.now()}`,
      role: "user",
      content: query,
    };

    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setSending(true);

    try {
      const response = await askAssistant(query);
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: "assistant",
          content: response.answer,
          sources: response.sources || [],
          observability: response.observability || null,
          isError: false,
        },
      ]);
      onMetricsChanged?.();
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          id: `e-${Date.now()}`,
          role: "assistant",
          content: err.message || "Could not reach the assistant backend.",
          sources: [],
          observability: null,
          isError: true,
        },
      ]);
    } finally {
      setSending(false);
    }
  }

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Chat</h1>
          <p className="chat-note">
            <Info size={14} />
            Messages stay in this browser session only (no server-side chat
            history).
          </p>
        </div>
        {messages.length > 0 && (
          <button
            type="button"
            className="btn-secondary"
            onClick={() => setMessages([])}
            disabled={sending}
          >
            <Trash2 size={15} />
            Clear chat
          </button>
        )}
      </div>

      <section className="chat-shell">
        <div className="chat-messages">
          {messages.length === 0 ? (
            <div className="chat-empty">
              <span className="icon-circle purple">
                <Sparkles size={24} strokeWidth={1.9} />
              </span>
              <h3>Ask your documents anything</h3>
              <p>
                Queries pass through PII masking, semantic cache lookup,
                pgvector retrieval, and relevance grading before returning a
                cited answer or safe fallback.
              </p>
            </div>
          ) : (
            messages.map((msg) =>
              msg.role === "user" ? (
                <div key={msg.id} className="msg-row user">
                  <div className="msg-bubble-user">{msg.content}</div>
                </div>
              ) : (
                <AssistantMessage key={msg.id} message={msg} />
              )
            )
          )}

          {sending && (
            <div className="msg-row assistant">
              <div
                className="msg-card-assistant"
                style={{
                  flexDirection: "row",
                  alignItems: "center",
                  gap: 10,
                  width: "fit-content",
                }}
              >
                <Loader2 size={16} className="spin" color="#2b62ea" />
                <span style={{ fontSize: 13.5, color: "#6b7280" }}>
                  Running pipeline…
                </span>
              </div>
            </div>
          )}
          <div ref={bottomRef} />
        </div>

        <form className="chat-composer" onSubmit={handleSubmit}>
          <input
            type="text"
            className="chat-input"
            placeholder="Ask a question about your uploaded documents…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={sending}
          />
          <button
            type="submit"
            className="btn-primary"
            disabled={sending || !input.trim()}
          >
            <Send size={15} />
            Send
          </button>
        </form>
      </section>
    </>
  );
}
