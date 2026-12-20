import { useRef, useState } from "react";

function formatSize(bytes) {
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(0)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export default function UploadBox({ onAnalyze, disabled }) {
  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const inputRef = useRef(null);

  function chooseFile(nextFile) {
    if (nextFile) setFile(nextFile);
  }

  function handleDrop(event) {
    event.preventDefault();
    setDragging(false);
    chooseFile(event.dataTransfer.files[0]);
  }

  return (
    <section className="card upload-card">
      <div className="section-heading">
        <span className="step-number">01</span>
        <div>
          <h2>Start a new review</h2>
          <p>Upload the original video you want to examine.</p>
        </div>
      </div>

      <div
        className={`dropzone${dragging ? " dragging" : ""}${file ? " has-file" : ""}`}
        onDragOver={(event) => {
          event.preventDefault();
          setDragging(true);
        }}
        onDragLeave={(event) => {
          if (!event.currentTarget.contains(event.relatedTarget)) setDragging(false);
        }}
        onDrop={handleDrop}
      >
        <input
          ref={inputRef}
          type="file"
          accept="video/*"
          disabled={disabled}
          hidden
          onChange={(event) => chooseFile(event.target.files[0])}
          aria-label="Choose a video to analyze"
        />
        <span className="dropzone-icon" aria-hidden="true">
          <svg viewBox="0 0 24 24" width="23" height="23" fill="none">
            <path d="M12 15V4m0 0L8 8m4-4 4 4" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />
            <path d="M5 14v4a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-4" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" />
          </svg>
        </span>
        <p className="dropzone-title">
          Drop your video here or{" "}
          <button type="button" disabled={disabled} onClick={() => inputRef.current?.click()}>
            browse files
          </button>
        </p>
        <p className="dropzone-hint">MP4, MOV, AVI and other common video formats</p>
      </div>

      {file && (
        <div className="selected-file">
          <span className="file-symbol" aria-hidden="true">
            <svg viewBox="0 0 20 20" width="17" height="17" fill="none">
              <path d="M4 3.5h7l5 5v8H4v-13Z" stroke="currentColor" strokeWidth="1.4" strokeLinejoin="round" />
              <path d="M11 3.5v5h5m-8 3 4 2.5-4 2.5v-5Z" fill="currentColor" />
            </svg>
          </span>
          <div className="file-details">
            <p className="file-name">{file.name}</p>
            <p className="file-size">{formatSize(file.size)}</p>
          </div>
        </div>
      )}

      <div className="upload-actions">
        <span className="privacy-note">
          <svg viewBox="0 0 16 16" width="14" height="14" fill="none" aria-hidden="true">
            <rect x="3" y="7" width="10" height="7" rx="1.5" stroke="currentColor" strokeWidth="1.3" />
            <path d="M5.2 7V5a2.8 2.8 0 1 1 5.6 0v2" stroke="currentColor" strokeWidth="1.3" />
          </svg>
          Evidence stays in your local workspace
        </span>
        <button disabled={!file || disabled} onClick={() => onAnalyze(file)}>
          {disabled ? "Working…" : "Analyze video"}
          {!disabled && (
            <svg viewBox="0 0 18 18" width="16" height="16" fill="none" aria-hidden="true">
              <path d="M3.5 9h10m-4-4 4 4-4 4" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
          )}
        </button>
      </div>
    </section>
  );
}
