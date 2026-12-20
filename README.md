
# Section 63+

Section 63+ is a prototype for reviewing video evidence. It estimates
AI-generation risk, records analysis events in a hash-chained custody log, and
generates a draft certificate for human review.

## What this is

The integrated application accepts video files and scores sampled video
windows with a CLIP-based detector. It shows the overall risk score and
per-window scores, records the source video's SHA-256 hash and custody events,
and creates a draft Section 63(4) certificate. On the first certificate
download, it stores the PDF and records its SHA-256 hash in the custody chain.

The score is an experimental indicator, not proof of AI generation or legal
authenticity. The integrated API does not currently analyze images or
documents, produce Grad-CAM explanations, or run Error Level Analysis. The
image classifier and dataset-preparation scripts in `detection-model/` are
separate research tools.

The project synopsis, methodology, and references are in [`docs/`](./docs).

## Team

| Member | Focus |
|---|---|
| P Prajwal | System architecture, video/image deepfake detection model |
| Sanskrut C Kodabagi | Chain-of-custody logging, Section 63 certificate mapping |
| Monish D N | Document/image tamper detection (ELA), dataset pipeline |
| N Bhushan | Backend integration, dashboard |

## Repository structure

```
section63-plus/
├── detection-model/      # Video detector, image-model experiments, and training
│   ├── data_prep/        # FaceForensics++ frame and face-crop preparation
│   ├── training/         # Model training scripts
│   ├── inference/        # Standalone inference scripts
│   └── video-detector/   # CLIP feature extraction and detector head
├── forensics-log/        # Hash-chained chain-of-custody module
├── certificate-gen/      # Section 63(4) certificate draft generator
├── backend/              # FastAPI service, SQLite storage, and tests
├── frontend/frontend/    # React + Vite upload and results dashboard
├── docs/                 # Synopsis, diagrams, and reports
└── README.md
```

## Tech stack

- **AI/ML:** PyTorch, OpenCV, and a CLIP vision backbone
- **Datasets:** FaceForensics++ (C23), Celeb-DF v2
- **Backend:** FastAPI
- **Database/logging:** SQLite + hashlib (SHA-256)
- **Certificate generation:** ReportLab (`certificate-gen`)
- **Frontend:** React, Vite, and Recharts

## Setup

Dependencies are module-specific. Install only the dependencies for the
component you are running. Generated databases, uploads, datasets, feature
files, extra model checkpoints, virtual environments, and `node_modules` are
intentionally excluded by [`.gitignore`](./.gitignore). The canonical
`detection-model/video-detector/head.pt` checkpoint is the exception.

### Backend and dashboard

The backend requires Python and the frontend requires Node.js 20.19+ or
22.12+. Start the backend in one terminal:

```powershell
python -m venv backend\.venv
backend\.venv\Scripts\python -m pip install -r backend\requirements.txt
backend\.venv\Scripts\python backend\run.py
```

Start the dashboard in another terminal:

```powershell
cd frontend\frontend
npm install
npm run dev
```

The API is available at `http://localhost:8000`, its OpenAPI documentation is
at `http://localhost:8000/docs`, and the dashboard is normally at
`http://localhost:5173`.

### Web deployment

The frontend is a static Vite application and can be deployed to Vercel:

- Root directory: `frontend/frontend`
- Build command: `npm run build`
- Output directory: `dist`
- Build environment variable: `VITE_API_URL` set to the public backend URL

Deploy the backend separately as a long-running Python web service. For
example, on Render, use the repository root so the detector checkpoint remains
available:

```sh
pip install -r backend/requirements.txt
cd backend && uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

Attach persistent storage and set `SECTION63_DATA_DIR` to its mount path.
Set `SECTION63_CORS_ORIGINS` to the exact public frontend origin. The service
uses local SQLite and an in-process analysis worker, so keep it to one instance
unless storage and job processing are redesigned for shared, durable services.
See the deployment details in
[`backend/README.md`](./backend/README.md) and
[`frontend/frontend/README.md`](./frontend/frontend/README.md).

The backend expects the video detector checkpoint at
`detection-model\video-detector\head.pt`. This is the canonical detector
checkpoint and is included in the repository. Other model checkpoints remain
ignored; set `SECTION63_CHECKPOINT` to use a different local checkpoint.

Useful backend settings are `SECTION63_DATA_DIR`,
`SECTION63_CHECKPOINT`, `SECTION63_MAX_UPLOAD_BYTES`, and
`SECTION63_CORS_ORIGINS`. See [`backend/README.md`](./backend/README.md).

### Certificate generator

Create an environment and install ReportLab:

```bash
cd certificate-gen
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install reportlab
python generate_certificate.py
```

The script writes `certificate.pdf` in the current directory. The reusable
template data is in `certificate_fields.py`; `generate_certificate()` expects
`part_a`, `part_b`, and `ai_annexure` dictionaries. Generated certificates are
drafts and must be reviewed and signed by the responsible officer or expert.

### Custody log

The `forensics-log` module uses SQLite and Python's standard library, so it
requires no third-party package installation. `custody_log.py` exposes
`init_db()`, `hash_file()`, `log_event()`, and `verify_chain()`.

`test_custody.py` is currently a demonstration script, not a repeatable
automated test: it appends events and edits row 2 to demonstrate tamper
detection. `custody_log.py` stores `custody.db` relative to the current working
directory. Run the demonstration only with a fresh, disposable database; a
repeat run against the same database reports a failed chain before the
tampering step. Do not run it against a real custody log.

### Detection model data preparation

```bash
cd detection-model/data_prep
python -m venv venv
# Windows PowerShell: venv\Scripts\Activate.ps1
# macOS/Linux: source venv/bin/activate
python -m pip install -r requirements.txt
```

See [`detection-model/data_prep/README.md`](./detection-model/data_prep/README.md)
for dataset preparation instructions. Do not commit raw videos, processed
datasets, extracted features, or model checkpoints.

## Status

Project in progress — final-year BCA project. Detector thresholds and model
performance need further evaluation. Review all outputs before relying on
them; do not use a public demo to process sensitive evidence.

## Legal grounding

The project explores AI-generation risk as an additional investigative signal
alongside electronic-evidence review. It does not interpret or replace the
requirements of the BSA, 2023. See [`docs/`](./docs) for the synopsis,
methodology, and references.
