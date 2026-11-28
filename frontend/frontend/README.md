# Section 63+ dashboard

This React and Vite application provides the upload and analysis-results
dashboard for the Section 63+ backend.

## Requirements

- Node.js 18 or newer
- The backend running at `http://localhost:8000`

## Development

From this directory:

```powershell
npm install
npm run dev
```

Open the URL printed by Vite, normally `http://localhost:5173`.

## Other commands

```powershell
npm run lint
npm run build
npm run preview
```

The backend URL is read from `VITE_API_URL`; it defaults to
`http://localhost:8000` for local development. For a production build, set
`VITE_API_URL` to the deployed API's base URL in the hosting provider's build
environment. For Cloudflare Pages, use `frontend/frontend` as the root
directory, `npm run build` as the build command, and `dist` as the output
directory.

The backend must allow the deployed frontend origin in
`SECTION63_CORS_ORIGINS`. The backend stores uploads and its SQLite database
on local disk, so ephemeral hosting can lose them when an instance restarts.
Do not use a demo deployment to store real evidence.

Keep `node_modules/` and Vite build output out of Git; they are covered by the
repository ignore rules.
