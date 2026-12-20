// All backend calls live in this one file.
// While the backend is not built, keep USE_MOCK = true.
// When the FastAPI backend is ready, set USE_MOCK = false (and check BASE_URL).

const USE_MOCK = false;
const BASE_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/+$/, "");

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// ---- 1. Upload a video, get back a job id ---------------------------------
export async function analyzeVideo(file) {
  if (USE_MOCK) {
    await sleep(1000);
    return { jobId: "demo-123", evidenceId: "EV-0001" };
  }
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${BASE_URL}/analyze`, { method: "POST", body: form });
  if (!res.ok) throw new Error(`Upload failed (${res.status})`);
  return res.json(); // expected: { jobId, evidenceId }
}

// ---- 2. Poll the job until status === "done" ------------------------------
let mockPolls = 0;
export async function getJob(jobId) {
  if (USE_MOCK) {
    await sleep(500);
    mockPolls += 1;
    if (mockPolls < 3) return { status: "processing" };
    mockPolls = 0;
    return {
      status: "done",
      riskScore: 0.82,
      windowScores: [
        { startSeconds: 0, endSeconds: 2, score: 0.2 },
        { startSeconds: 5, endSeconds: 7, score: 0.3 },
        { startSeconds: 10, endSeconds: 12, score: 0.7 },
        { startSeconds: 15, endSeconds: 17, score: 0.9 },
      ],
      model: "CLIP ViT + linear head (demo)",
    };
  }
  const res = await fetch(`${BASE_URL}/jobs/${jobId}`);
  if (!res.ok) throw new Error(`Could not fetch job (${res.status})`);
  return res.json(); // expected: { status, riskScore, windowScores, model }
}

// ---- 3. Chain-of-custody log ----------------------------------------------
export async function getCustodyLog(evidenceId) {
  if (USE_MOCK) {
    await sleep(300);
    return {
      chainValid: true,
      entries: [
        { id: 1, timestamp: "2026-11-03T18:50:00+05:30", action: "FILE_RECEIVED", fileHash: "9f2c...a1", prevHash: "0000...00" },
        { id: 2, timestamp: "2026-11-03T18:50:04+05:30", action: "AI_ANALYSIS_RUN", fileHash: "9f2c...a1", prevHash: "4be1...7d" },
        { id: 3, timestamp: "2026-11-03T18:50:09+05:30", action: "RESULT_STORED", fileHash: "9f2c...a1", prevHash: "c03a...19" },
      ],
    };
  }
  const res = await fetch(`${BASE_URL}/custody/${evidenceId}`);
  if (!res.ok) throw new Error(`Could not fetch custody log (${res.status})`);
  return res.json(); // expected: { chainValid, entries: [...] }
}

// ---- 4. Certificate PDF link ----------------------------------------------
export function certificateUrl(evidenceId) {
  return `${BASE_URL}/certificate/${evidenceId}`;
}
