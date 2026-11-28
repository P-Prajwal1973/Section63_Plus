# Section 63+ backend

This FastAPI service accepts a video, records its SHA-256 hash in a chained
custody log, runs the video detector in a background worker, and generates a
draft certificate PDF for the frontend.

## Run locally

From the repository root:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python -m pip install -r backend\requirements.txt
backend\.venv\Scripts\python backend\run.py
```

The detector loads `detection-model\video-detector\head.pt` by default. This
canonical checkpoint is included in the repository. Set
`SECTION63_CHECKPOINT` to use another checkpoint. Detector dependencies and
the CLIP backbone are loaded only when the first analysis job starts.

The API is available at `http://localhost:8000`; interactive documentation is
at `http://localhost:8000/docs`.

## API endpoints

- `GET /health` — service health check
- `POST /analyze` — upload a supported video and create an analysis job
- `GET /jobs/{job_id}` — retrieve job status and analysis results
- `GET /custody/{evidence_id}` — retrieve the hash-chained custody log
- `GET /certificate/{evidence_id}` — download the draft certificate PDF after
  analysis completes

## Configuration

- `SECTION63_CHECKPOINT` — detector checkpoint path
- `SECTION63_DATA_DIR` — directory for SQLite data and uploaded videos
- `SECTION63_MAX_UPLOAD_BYTES` — upload limit in bytes; defaults to 500 MiB
- `SECTION63_CORS_ORIGINS` — comma-separated allowed frontend origins

By default, local runtime data is written below `backend\data`. This directory
is ignored and must not be committed.
