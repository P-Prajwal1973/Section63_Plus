# Section 63+ backend

The FastAPI service accepts video uploads, records their SHA-256 hashes in a
hash-chained custody log, runs the detector in a background worker, and
generates a draft certificate PDF. The score is an experimental indicator and
must not be treated as proof or a legal conclusion.

## Run locally

From the repository root in PowerShell:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python -m pip install -r backend\requirements.txt
backend\.venv\Scripts\python backend\run.py
```

The API is available at `http://localhost:8000`; interactive documentation is
at `http://localhost:8000/docs`. Detector dependencies and the CLIP backbone
are loaded when the first analysis job starts. The CLIP backbone is downloaded
on first use.

Run the backend tests from the `backend` directory:

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -v
```

## API

- `GET /health` — service health check
- `POST /analyze` — upload a supported video and create an analysis job
- `GET /jobs/{job_id}` — retrieve job status and analysis results
- `GET /custody/{evidence_id}` — retrieve the hash-chained custody log
- `GET /certificate/{evidence_id}` — download the draft certificate after
  analysis completes

The first certificate download stores the generated PDF and its SHA-256 hash.
The hash is added to the custody chain as a `CERTIFICATE_GENERATED` event,
returned in the `X-Certificate-SHA256` response header, and the same stored PDF
is returned on subsequent downloads.

## Deploy the backend

Deploy this as a long-running Python web service, not a serverless function.
The API writes uploads and SQLite data to disk and uses an in-process worker.
For a Render web service, use the repository root as the service root so the
included detector checkpoint remains available:

```sh
pip install -r backend/requirements.txt
cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Attach a persistent disk mounted at `/var/data`, then set
`SECTION63_DATA_DIR=/var/data`. Set `SECTION63_CORS_ORIGINS` to the exact
frontend origin, for example `https://your-project.vercel.app`. Set
`VITE_API_URL` in the frontend deployment to this service's public URL.

This implementation uses SQLite and an in-process analysis worker; run one
service instance. Horizontal scaling or durable background jobs require
shared database, file storage, and job-queue services.

## Configuration

- `SECTION63_CHECKPOINT` — detector checkpoint path; defaults to
  `detection-model/video-detector/head.pt` in the repository
- `SECTION63_DATA_DIR` — directory for SQLite data and uploaded videos;
  defaults to `backend/data`
- `SECTION63_MAX_UPLOAD_BYTES` — upload limit in bytes; defaults to 500 MiB
- `SECTION63_CORS_ORIGINS` — comma-separated allowed frontend origins;
  defaults to local development origins

Do not process real or sensitive evidence in an unauthenticated public demo.
