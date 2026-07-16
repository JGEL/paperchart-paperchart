"use client";

import {
  ChangeEvent,
  DragEvent,
  KeyboardEvent,
  useId,
  useRef,
  useState,
} from "react";

import { uploadPaper } from "../services/papers";
import type { Paper } from "../types/paper";

const MAX_FILE_SIZE_BYTES = 50 * 1024 * 1024;

function formatBytes(bytes: number): string {
  if (bytes < 1024) {
    return `${bytes} B`;
  }

  const units = ["KB", "MB", "GB"];
  let value = bytes / 1024;
  let unitIndex = 0;

  while (value >= 1024 && unitIndex < units.length - 1) {
    value /= 1024;
    unitIndex += 1;
  }

  return `${value.toFixed(value >= 10 ? 1 : 2)} ${units[unitIndex]}`;
}

function validateFile(file: File): string | null {
  if (!file.name.toLowerCase().endsWith(".pdf")) {
    return "Choose a file with a .pdf extension.";
  }

  if (file.size === 0) {
    return "The selected file is empty.";
  }

  if (file.size > MAX_FILE_SIZE_BYTES) {
    return "The PDF exceeds the current 50 MB upload limit.";
  }

  return null;
}

export default function PaperUpload() {
  const inputId = useId();
  const inputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [paper, setPaper] = useState<Paper | null>(null);
  const [isDuplicate, setIsDuplicate] = useState(false);

  async function processFile(file: File): Promise<void> {
    const validationError = validateFile(file);
    if (validationError) {
      setError(validationError);
      setPaper(null);
      return;
    }

    setError(null);
    setPaper(null);
    setProgress(0);
    setIsUploading(true);

    try {
      const result = await uploadPaper(file, { onProgress: setProgress });
      setPaper(result.paper);
      setIsDuplicate(result.duplicate);
      setProgress(100);
    } catch (uploadError) {
      setError(
        uploadError instanceof Error
          ? uploadError.message
          : "The upload failed.",
      );
    } finally {
      setIsUploading(false);
      if (inputRef.current) {
        inputRef.current.value = "";
      }
    }
  }

  function handleInputChange(event: ChangeEvent<HTMLInputElement>): void {
    const [file] = Array.from(event.target.files ?? []);
    if (file) {
      void processFile(file);
    }
  }

  function handleDrop(event: DragEvent<HTMLDivElement>): void {
    event.preventDefault();
    setIsDragging(false);

    const [file] = Array.from(event.dataTransfer.files);
    if (file && !isUploading) {
      void processFile(file);
    }
  }

  function openFilePicker(): void {
    if (!isUploading) {
      inputRef.current?.click();
    }
  }

  function handleKeyDown(event: KeyboardEvent<HTMLDivElement>): void {
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      openFilePicker();
    }
  }

  return (
    <section className="upload-panel" aria-labelledby="upload-title">
      <div className="upload-copy">
        <p className="section-label">First workflow</p>
        <h2 id="upload-title">Upload a scientific paper</h2>
        <p>
          PaperChart validates the file, calculates its SHA-256 fingerprint,
          stores it, and records its metadata before any extraction begins.
        </p>
      </div>

      <div
        className={`drop-zone${isDragging ? " is-dragging" : ""}${isUploading ? " is-busy" : ""}`}
        onClick={openFilePicker}
        onDragEnter={(event) => {
          event.preventDefault();
          if (!isUploading) setIsDragging(true);
        }}
        onDragOver={(event) => event.preventDefault()}
        onDragLeave={(event) => {
          if (
            !event.currentTarget.contains(event.relatedTarget as Node | null)
          ) {
            setIsDragging(false);
          }
        }}
        onDrop={handleDrop}
        onKeyDown={handleKeyDown}
        role="button"
        tabIndex={0}
        aria-disabled={isUploading}
      >
        <input
          ref={inputRef}
          id={inputId}
          className="file-input"
          type="file"
          accept="application/pdf,.pdf"
          onChange={handleInputChange}
          disabled={isUploading}
        />
        <span className="upload-icon" aria-hidden="true">
          PDF
        </span>
        <strong>{isUploading ? "Uploading paper…" : "Drop a PDF here"}</strong>
        <span>
          {isUploading
            ? `${progress}% complete`
            : "or click to choose a file · maximum 50 MB"}
        </span>

        {isUploading ? (
          <div
            className="progress-track"
            aria-label={`Upload progress: ${progress}%`}
          >
            <div className="progress-value" style={{ width: `${progress}%` }} />
          </div>
        ) : null}
      </div>

      {error ? (
        <p className="upload-message error-message" role="alert">
          {error}
        </p>
      ) : null}

      {paper ? (
        <article className="paper-result" aria-live="polite">
          <div>
            <p className="result-state">
              {isDuplicate ? "Already stored" : "Upload complete"}
            </p>
            <h3>{paper.original_filename}</h3>
            <p>
              {formatBytes(paper.size_bytes)} · status: {paper.status}
            </p>
          </div>
          <dl>
            <div>
              <dt>Paper ID</dt>
              <dd>{paper.id}</dd>
            </div>
            <div>
              <dt>SHA-256</dt>
              <dd title={paper.sha256}>{paper.sha256.slice(0, 20)}…</dd>
            </div>
            <div>
              <dt>Document type</dt>
              <dd>{paper.document_type}</dd>
            </div>
            <div>
              <dt>Pages</dt>
              <dd>{paper.page_count ?? "Not detected"}</dd>
            </div>
          </dl>
          <section
            className="metadata-review"
            aria-label="Detected document metadata"
          >
            <div className="metadata-heading">
              <div>
                <p className="section-label">Metadata review</p>
                <h4>{paper.title ?? "Title not detected"}</h4>
              </div>
              <span
                className={`metadata-badge metadata-${paper.metadata_status}`}
              >
                {paper.metadata_status}
              </span>
            </div>
            <dl className="metadata-grid">
              <div>
                <dt>Authors</dt>
                <dd>
                  {paper.authors.length
                    ? paper.authors.join(", ")
                    : "Not detected"}
                </dd>
              </div>
              <div>
                <dt>DOI</dt>
                <dd>{paper.doi ?? "Not detected — normal for drafts"}</dd>
              </div>
              <div>
                <dt>Journal</dt>
                <dd>{paper.journal ?? "Not detected"}</dd>
              </div>
              <div>
                <dt>Year</dt>
                <dd>{paper.publication_year ?? "Not detected"}</dd>
              </div>
              <div>
                <dt>Version</dt>
                <dd>{paper.version_label ?? "Not detected"}</dd>
              </div>
              <div>
                <dt>Title source</dt>
                <dd>
                  {String(paper.metadata_sources.title ?? "Not detected")}
                </dd>
              </div>
            </dl>
          </section>
        </article>
      ) : null}
    </section>
  );
}
