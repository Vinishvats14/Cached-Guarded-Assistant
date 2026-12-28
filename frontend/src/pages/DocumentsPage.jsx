import React, { useRef, useState } from "react";
import {
  AlertCircle,
  CheckCircle2,
  FileText,
  Loader2,
  RefreshCw,
  Upload,
  X,
} from "lucide-react";
import { uploadDocument } from "../api.js";

const ALLOWED_EXTENSIONS = [".pdf", ".docx", ".txt"];
const MAX_FILE_SIZE_BYTES = 20 * 1024 * 1024;

function formatBytes(bytes) {
  if (bytes == null || Number.isNaN(bytes)) return "—";
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function formatDate(isoString) {
  if (!isoString) return "—";
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return isoString;
  return date.toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

function getExtension(filename) {
  const index = filename.lastIndexOf(".");
  return index >= 0 ? filename.slice(index).toLowerCase() : "";
}

export default function DocumentsPage({
  documents,
  loading,
  error,
  onRefresh,
}) {
  const fileInputRef = useRef(null);
  const [selectedFile, setSelectedFile] = useState(null);
  const [isDragging, setIsDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [banner, setBanner] = useState(null);

  function validateAndSelect(file) {
    if (!file) return;
    const ext = getExtension(file.name);
    if (!ALLOWED_EXTENSIONS.includes(ext)) {
      setBanner({
        type: "error",
        text: "Only PDF, DOCX, and TXT files are allowed.",
      });
      return;
    }
    if (file.size === 0) {
      setBanner({
        type: "error",
        text: "Selected file is empty.",
      });
      return;
    }
    if (file.size > MAX_FILE_SIZE_BYTES) {
      setBanner({
        type: "error",
        text: "Maximum file size is 20 MB.",
      });
      return;
    }
    setBanner(null);
    setSelectedFile(file);
  }

  async function handleUpload() {
    if (!selectedFile || uploading) return;
    setUploading(true);
    setBanner(null);

    try {
      const result = await uploadDocument(selectedFile);
      setBanner({
        type: "success",
        text: `${result.filename} uploaded (ID #${result.document_id}, status: ${result.status}). ${result.message}`,
      });
      setSelectedFile(null);
      if (fileInputRef.current) fileInputRef.current.value = "";
      await onRefresh();
    } catch (err) {
      setBanner({
        type: "error",
        text: err.message || "Failed to upload document.",
      });
    } finally {
      setUploading(false);
    }
  }

  function handleDrop(event) {
    event.preventDefault();
    setIsDragging(false);
    const file = event.dataTransfer.files?.[0];
    validateAndSelect(file);
  }

  return (
    <>
      <div className="page-header">
        <div>
          <h1 className="page-title">Documents</h1>
          <p className="page-subtitle">
            Upload PDF, DOCX, or TXT files (max 20 MB) and track ingestion
            status.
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

      {banner && (
        <div className={`status-banner ${banner.type}`} role="status">
          <div className="banner-left">
            {banner.type === "error" ? (
              <AlertCircle size={18} />
            ) : (
              <CheckCircle2 size={18} />
            )}
            <span>{banner.text}</span>
          </div>
          <button
            type="button"
            className="banner-close"
            onClick={() => setBanner(null)}
            aria-label="Dismiss message"
          >
            <X size={16} />
          </button>
        </div>
      )}

      <section className="surface-card">
        <div className="surface-card-header">
          <h2 className="surface-card-title">
            <Upload size={18} strokeWidth={2} color="#2b62ea" />
            Upload Document
          </h2>
        </div>

        <div
          className={`upload-zone ${isDragging ? "dragging" : ""}`}
          role="button"
          tabIndex={0}
          onClick={() => fileInputRef.current?.click()}
          onKeyDown={(e) => {
            if (e.key === "Enter" || e.key === " ") {
              e.preventDefault();
              fileInputRef.current?.click();
            }
          }}
          onDragOver={(e) => {
            e.preventDefault();
            setIsDragging(true);
          }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
        >
          <span className="icon-circle blue">
            <Upload size={22} strokeWidth={1.9} />
          </span>
          <p className="upload-title">
            Drop a file here, or click to browse
          </p>
          <p className="upload-hint">
            Supports .pdf, .docx, and .txt files up to 20 MB
          </p>
          <input
            ref={fileInputRef}
            type="file"
            accept=".pdf,.docx,.txt"
            className="file-input-hidden"
            onChange={(e) => validateAndSelect(e.target.files?.[0])}
          />
        </div>

        {selectedFile && (
          <div className="selected-file-bar">
            <div className="selected-file-info">
              <FileText size={18} color="#2b62ea" />
              <span className="selected-file-name">{selectedFile.name}</span>
              <span className="selected-file-size">
                {formatBytes(selectedFile.size)}
              </span>
            </div>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <button
                type="button"
                className="btn-secondary"
                onClick={() => {
                  setSelectedFile(null);
                  if (fileInputRef.current) fileInputRef.current.value = "";
                }}
                disabled={uploading}
              >
                Remove
              </button>
              <button
                type="button"
                className="btn-primary"
                onClick={handleUpload}
                disabled={uploading}
              >
                {uploading ? (
                  <>
                    <Loader2 size={15} className="spin" />
                    Uploading…
                  </>
                ) : (
                  <>
                    <Upload size={15} />
                    Upload
                  </>
                )}
              </button>
            </div>
          </div>
        )}
      </section>

      <section className="surface-card">
        <div className="surface-card-header">
          <h2 className="surface-card-title">
            <FileText size={18} strokeWidth={2} color="#2b62ea" />
            Uploaded Documents
          </h2>
          {documents && !error && (
            <span className="badge blue">{documents.length} total</span>
          )}
        </div>

        {error ? (
          <div className="status-banner error">
            <div className="banner-left">
              <AlertCircle size={18} />
              <span>Could not load documents: {error}</span>
            </div>
          </div>
        ) : loading && !documents ? (
          <div className="empty-state">
            <Loader2 size={24} className="spin" color="#2b62ea" />
            <p>Loading uploaded documents…</p>
          </div>
        ) : !documents || documents.length === 0 ? (
          <div className="empty-state">
            <span className="icon-circle blue">
              <FileText size={22} />
            </span>
            <h4>No documents yet</h4>
            <p>
              Upload a PDF, DOCX, or TXT file above to start building your
              searchable repository.
            </p>
          </div>
        ) : (
          <div className="table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>Filename</th>
                  <th>Status</th>
                  <th>Type</th>
                  <th>Size</th>
                  <th>Uploaded</th>
                </tr>
              </thead>
              <tbody>
                {documents.map((doc) => {
                  const statusClass =
                    doc.status === "processed" ||
                    doc.status === "processing" ||
                    doc.status === "failed"
                      ? doc.status
                      : "neutral";
                  return (
                    <tr key={doc.id}>
                      <td>
                        <div className="doc-name-cell">
                          <FileText size={16} color="#3b66f5" />
                          <span>{doc.filename}</span>
                        </div>
                      </td>
                      <td>
                        <span className={`badge ${statusClass}`}>
                          {doc.status}
                        </span>
                      </td>
                      <td>{getExtension(doc.filename).replace(".", "").toUpperCase() || doc.content_type}</td>
                      <td>{formatBytes(doc.file_size_bytes)}</td>
                      <td>{formatDate(doc.created_at)}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </>
  );
}
