
# Section 63+

AI-assisted analysis of potentially AI-generated or tampered video evidence,
with chain-of-custody logging and draft certificate generation aligned to
Section 63 of India's Bharatiya Sakshya Adhiniyam (BSA), 2023.

## What this is

A forensic pre-certification tool for cyber-cell investigators. Before electronic evidence (video, image, or document) goes into a Section 63(4) certificate for court, this tool:

1. **Detects** whether video/image evidence is AI-generated or manipulated (deepfake detection), with a secondary tamper-check for documents/static images (Error Level Analysis).
2. **Explains** its verdict visually (Grad-CAM heatmaps) rather than returning a black-box score.
3. **Logs** every step of its own analysis into a tamper-evident, hash-chained record.
4. **Drafts** the Section 63(4) certificate automatically, with an added "AI-Generation Risk Annexure" that the current certificate format doesn't include.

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
├── detection-model/      # Video/image deepfake detection (Prajwal)
│   ├── data_prep/        # FaceForensics++ frame and face-crop preparation
│   ├── training/         # Model training scripts
│   ├── inference/        # Standalone inference scripts
│   └── video-detector/   # CLIP feature extraction and detector head
├── forensics-log/        # Hash-chained chain-of-custody module
├── certificate-gen/      # Section 63(4) certificate draft generator
├── backend/              # FastAPI service and local SQLite storage
├── frontend/frontend/    # React + Vite upload and results dashboard
├── docs/                 # Synopsis, diagrams, and reports
└── README.md
```

## Tech stack

- **AI/ML:** PyTorch, OpenCV, facenet-pytorch (MTCNN), pytorch-grad-cam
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

The backend requires Python and the frontend requires Node.js and npm. Start
the backend in one terminal:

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

For a static frontend deployment, use `frontend\frontend` as the hosting
root, `npm run build` as the build command, and `dist` as the output
directory. Set the build environment variable `VITE_API_URL` to the deployed
backend URL. Configure the backend's `SECTION63_CORS_ORIGINS` with the
frontend's public origin. Review the
[`frontend/frontend/README.md`](./frontend/frontend/README.md) deployment
notes before using a public demo.

The backend expects a detector checkpoint at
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

Project in progress — final-year BCA project. The certificate generator and
custody logger can run independently, while the backend integrates video
upload, asynchronous analysis, custody events, and certificate download.

## Legal grounding

This project is built around a documented gap in India's electronic evidence law: Section 63 of the BSA, 2023 authenticates that evidence hasn't been altered *since capture*, but does not test whether content was AI-generated *at* capture. See `/docs` for full literature survey and references.
