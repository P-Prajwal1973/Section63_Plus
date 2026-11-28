import { useState } from "react";

export default function UploadBox({ onAnalyze, disabled }) {
  const [file, setFile] = useState(null);

  return (
    <section className="card">
      <h2>1. Upload video</h2>
      <input
        type="file"
        accept="video/*"
        disabled={disabled}
        onChange={(e) => setFile(e.target.files[0] || null)}
      />
      {file && (
        <p className="muted">
          {file.name} ({(file.size / (1024 * 1024)).toFixed(1)} MB)
        </p>
      )}
      <button disabled={!file || disabled} onClick={() => onAnalyze(file)}>
        {disabled ? "Working…" : "Analyze"}
      </button>
    </section>
  );
}
