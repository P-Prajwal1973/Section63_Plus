# Section 63+ documentation

This directory contains the project synopsis, literature survey, methodology,
architecture notes, diagrams, and supporting reports.

The integrated application currently accepts video evidence, displays
AI-generation risk estimates, records hash-chained custody events, and creates
a draft certificate. Its detector score is experimental and does not replace
review by a responsible officer, forensic expert, or legal professional.

Implementation and setup documentation:

- [`../README.md`](../README.md) — project overview, local setup, and deployment
- [`../backend/README.md`](../backend/README.md) — API, configuration, and
  backend deployment
- [`../frontend/frontend/README.md`](../frontend/frontend/README.md) —
  dashboard setup and Vercel deployment
- [`../detection-model/data_prep/README.md`](../detection-model/data_prep/README.md) —
  standalone dataset preparation
