# Section 63+ dashboard

The React and Vite frontend uploads a video to the Section 63+ API and displays
the overall risk score, sampled-window scores, custody log, and draft
certificate link. It is a static web app; the API must be deployed separately.

## Requirements and local development

- Node.js 20.19+ or 22.12+
- The backend running at `http://localhost:8000`

From this directory:

```powershell
npm install
npm run dev
```

Open the URL printed by Vite, normally `http://localhost:5173`.

Useful checks:

```powershell
npm run lint
npm run build
```

## Deploy to Vercel

Import the repository into Vercel and configure the project:

- Root directory: `frontend/frontend`
- Framework preset: Vite
- Build command: `npm run build`
- Output directory: `dist`
- Environment variable: `VITE_API_URL` set to the deployed backend base URL

Redeploy after setting or changing `VITE_API_URL`, because Vite reads it at
build time. The backend must set `SECTION63_CORS_ORIGINS` to the exact Vercel
site origin, including `https://`.

## Backend and evidence storage

The backend runs separately from this static frontend. Its SQLite database and
uploaded videos are stored on local disk, so the backend host must provide
persistent storage. See [`../../backend/README.md`](../../backend/README.md)
for API and deployment instructions.

Do not use an unauthenticated public demo to store real or sensitive evidence.
