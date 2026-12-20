import { useState } from "react";
import { analyzeVideo, getJob, getCustodyLog } from "./api";
import UploadBox from "./components/UploadBox";
import ScoreCard from "./components/ScoreCard";
import FrameTimeline from "./components/FrameTimeline";
import CustodyLog from "./components/CustodyLog";
import CertificateButton from "./components/CertificateButton";
import "./App.css";

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

function BrandMark() {
  return (
    <span className="brand-mark" aria-hidden="true">
      <svg viewBox="0 0 24 24" width="21" height="21" fill="none">
        <path d="M12 3.5 19 6v5.5c0 4.2-2.8 7.5-7 9-4.2-1.5-7-4.8-7-9V6l7-2.5Z" stroke="currentColor" strokeWidth="1.7" />
        <path d="m9 12 2 2 4-4" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    </span>
  );
}

function ProcessCard() {
  return (
    <aside className="card process-card">
      <p className="process-kicker">Your review, step by step</p>
      <h2>Built for careful evidence review.</h2>
      <p>
        A transparent workflow to help you examine video evidence and keep a
        verifiable record of each step.
      </p>
      <div className="process-list">
        <div className="process-item">
          <span className="process-icon" aria-hidden="true">01</span>
          <div>
            <strong>Secure intake</strong>
            <span>Record the original file and its hash.</span>
          </div>
        </div>
        <div className="process-item">
          <span className="process-icon" aria-hidden="true">02</span>
          <div>
            <strong>Frame analysis</strong>
            <span>Review an AI-generation risk estimate.</span>
          </div>
        </div>
        <div className="process-item">
          <span className="process-icon" aria-hidden="true">03</span>
          <div>
            <strong>Review &amp; certify</strong>
            <span>Inspect custody details and draft a certificate.</span>
          </div>
        </div>
      </div>
    </aside>
  );
}

export default function App() {
  const [status, setStatus] = useState("idle");
  const [error, setError] = useState("");
  const [evidenceId, setEvidenceId] = useState(null);
  const [result, setResult] = useState(null);
  const [custody, setCustody] = useState(null);

  async function handleAnalyze(file) {
    try {
      setError("");
      setResult(null);
      setCustody(null);
      setEvidenceId(null);
      setStatus("uploading");

      const { jobId, evidenceId: newEvidenceId } = await analyzeVideo(file);
      setEvidenceId(newEvidenceId);
      setStatus("processing");

      let job = await getJob(jobId);
      while (job.status === "processing") {
        await sleep(2000);
        job = await getJob(jobId);
      }
      if (job.status !== "done") {
        throw new Error(job.error || "Analysis failed on the server.");
      }

      setResult(job);
      setCustody(await getCustodyLog(newEvidenceId));
      setStatus("done");
    } catch (err) {
      setError(err.message || "Something went wrong.");
      setStatus("error");
    }
  }

  const busy = status === "uploading" || status === "processing";

  return (
    <div className="page">
      <header className="topbar">
        <a className="brand" href="#" aria-label="Section 63 Plus home">
          <BrandMark />
          <span className="brand-name">SECTION <span>63+</span></span>
        </a>
        <div className="topbar-right">
          <span className="workspace-label">Evidence review workspace</span>
          <span className="workspace-pill"><span className="status-dot" /> LOCAL WORKSPACE</span>
        </div>
      </header>

      <main>
        <section className="hero">
          <div>
            <p className="eyebrow">Digital evidence analysis suite</p>
            <h1>A clearer view of your <span>video evidence.</span></h1>
            <p className="hero-copy">
              Screen videos for potential AI generation, examine frame-level
              signals, and prepare a Section 63(4) certificate draft.
            </p>
          </div>
          <div className="legal-chip">
            <svg viewBox="0 0 20 20" width="17" height="17" fill="none" aria-hidden="true">
              <path d="M10 2.7 16 5v4.7c0 3.6-2.4 6.4-6 7.7-3.6-1.3-6-4.1-6-7.7V5l6-2.3Z" stroke="currentColor" strokeWidth="1.5" />
              <path d="m7.5 9.8 1.7 1.7 3.5-3.7" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" />
            </svg>
            Section 63(4) workflow
          </div>
        </section>

        <section className="intake-layout" aria-label="Start video analysis">
          <UploadBox onAnalyze={handleAnalyze} disabled={busy} />
          <ProcessCard />
        </section>

        {busy && (
          <div className="status-panel" role="status" aria-live="polite">
            <span className="loading-spinner" aria-hidden="true" />
            <div>
              <strong>{status === "uploading" ? "Uploading your video" : "Analyzing video frames"}</strong>
              <span>
                {status === "uploading"
                  ? "Secure intake is in progress. Keep this page open."
                  : "This may take a little while. Keep this page open while the analysis runs."}
              </span>
            </div>
          </div>
        )}
        {status === "error" && (
          <div className="error-panel" role="alert">
            <div>
              <strong>We couldn’t complete the analysis</strong>
              <span>{error}</span>
            </div>
          </div>
        )}

        {result && (
          <section className="results">
            <div className="results-heading">
              <div>
                <h2>Analysis overview</h2>
                <p>Review the model output alongside the source evidence.</p>
              </div>
              <span className="workspace-pill"><span className="status-dot" /> REVIEW READY</span>
            </div>
            <div className="result-grid">
              <ScoreCard score={result.riskScore} model={result.model} />
              {Array.isArray(result.windowScores) && (
                <FrameTimeline windowScores={result.windowScores} />
              )}
            </div>
            {custody && <CustodyLog log={custody} />}
            {status === "done" && (
              <CertificateButton evidenceId={evidenceId} />
            )}
          </section>
        )}
      </main>

      <footer className="footer-note">
        <span><strong>Section 63+</strong> · Forensic pre-certification workspace</span>
        <span>Analysis is an indicator, not a substitute for expert review.</span>
      </footer>
    </div>
  );
}
