import { useState } from "react";
import { analyzeVideo, getJob, getCustodyLog } from "./api";
import UploadBox from "./components/UploadBox";
import ScoreCard from "./components/ScoreCard";
import FrameTimeline from "./components/FrameTimeline";
import CustodyLog from "./components/CustodyLog";
import CertificateButton from "./components/CertificateButton";
import "./App.css";

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export default function App() {
  // status: "idle" | "uploading" | "processing" | "done" | "error"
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

      setStatus("uploading");
      const { jobId, evidenceId } = await analyzeVideo(file);
      setEvidenceId(evidenceId);

      // Poll every 2 seconds until the backend says it is done.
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

      setCustody(await getCustodyLog(evidenceId));
      setStatus("done");
    } catch (err) {
      setError(err.message || "Something went wrong.");
      setStatus("error");
    }
  }

  const busy = status === "uploading" || status === "processing";

  return (
    <div className="page">
      <header>
        <h1>Section 63+ Evidence Analyzer</h1>
        <p>Check whether a video looks AI-generated and draft the certificate annexure.</p>
      </header>

      <UploadBox onAnalyze={handleAnalyze} disabled={busy} />

      {status === "uploading" && <p className="info">Uploading video…</p>}
      {status === "processing" && <p className="info">Analyzing frames… this can take a while.</p>}
      {status === "error" && <p className="error">{error}</p>}

      {result && (
        <>
          <ScoreCard score={result.riskScore} model={result.model} />
          {Array.isArray(result.frameScores) && (
            <FrameTimeline frameScores={result.frameScores} />
          )}
        </>
      )}
      {custody && <CustodyLog log={custody} />}
      {status === "done" && <CertificateButton evidenceId={evidenceId} />}
    </div>
  );
}
