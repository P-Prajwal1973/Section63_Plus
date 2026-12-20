import hashlib
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from .certificate import build_certificate
from .config import (
    ALLOWED_VIDEO_EXTENSIONS, CHECKPOINT_PATH, CORS_ORIGINS, DATABASE_PATH,
    MAX_UPLOAD_BYTES, UPLOAD_DIR,
)
from .detector import Detector
from .storage import Store


app = FastAPI(title="Section 63+ Evidence Analyzer", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
store = Store(DATABASE_PATH)
detector = Detector(CHECKPOINT_PATH)
executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="video-analysis")


def analyze_job(job_id, evidence_id, file_path):
    try:
        result = detector.predict(file_path)
        store.update_job(job_id, "done", result=result)
        store.add_custody(evidence_id, "AI_ANALYSIS_RUN", store.get_evidence(evidence_id)["file_hash"])
        store.add_custody(evidence_id, "RESULT_STORED", store.get_evidence(evidence_id)["file_hash"])
    except Exception as exc:
        store.update_job(job_id, "failed", error=str(exc))
        store.add_custody(evidence_id, "ANALYSIS_FAILED", store.get_evidence(evidence_id)["file_hash"])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze")
async def analyze(file: UploadFile = File(...)):
    extension = Path(file.filename or "").suffix.lower()
    if extension not in ALLOWED_VIDEO_EXTENSIONS:
        raise HTTPException(415, "Unsupported video format.")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    job_id = uuid.uuid4().hex
    evidence_id = f"EV-{uuid.uuid4().hex[:8].upper()}"
    file_path = UPLOAD_DIR / f"{job_id}{extension}"
    digest = hashlib.sha256()
    total = 0
    try:
        with file_path.open("wb") as target:
            while chunk := await file.read(1024 * 1024):
                total += len(chunk)
                if total > MAX_UPLOAD_BYTES:
                    raise HTTPException(413, "Video exceeds the upload size limit.")
                digest.update(chunk)
                target.write(chunk)
    except HTTPException:
        file_path.unlink(missing_ok=True)
        raise
    except Exception:
        file_path.unlink(missing_ok=True)
        raise HTTPException(400, "Could not store the uploaded video.")

    store.create_job(job_id, evidence_id, file.filename or file_path.name, file_path, digest.hexdigest())
    executor.submit(analyze_job, job_id, evidence_id, file_path)
    return {"jobId": job_id, "evidenceId": evidence_id}


@app.get("/jobs/{job_id}")
def get_job(job_id: str):
    row = store.get_job(job_id)
    if row is None:
        raise HTTPException(404, "Job not found.")
    response = {"status": row["status"]}
    if row["status"] == "done":
        import json
        response.update(json.loads(row["result_json"]))
    if row["status"] == "failed":
        response["error"] = row["error"] or "Analysis failed."
    return response


@app.get("/custody/{evidence_id}")
def get_custody(evidence_id: str):
    if store.get_evidence(evidence_id) is None:
        raise HTTPException(404, "Evidence not found.")
    return store.custody_log(evidence_id)


@app.get("/certificate/{evidence_id}")
def certificate(evidence_id: str):
    evidence = store.get_evidence(evidence_id)
    if evidence is None:
        raise HTTPException(404, "Evidence not found.")
    if evidence["status"] != "done":
        raise HTTPException(409, "Certificate is available after analysis completes.")
    import json
    certificate_file = store.get_certificate(evidence_id)
    if certificate_file is None:
        result = json.loads(evidence["result_json"])
        custody = store.custody_log(evidence_id)
        certificate_pdf = build_certificate(evidence, result, custody)
        certificate_pdf, certificate_hash = store.save_certificate(
            evidence_id, certificate_pdf
        )
    else:
        certificate_pdf, certificate_hash = certificate_file
    return Response(
        certificate_pdf,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{evidence_id}.pdf"',
            "X-Certificate-SHA256": certificate_hash,
        },
    )
