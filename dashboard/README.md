# Dashboard

Single-page results view (React, TypeScript, Vite, Plotly basic bundle). The browser reads one file, `public/data.json`.

- Export data (repo root): `uv run python dashboard/export_data.py`. Reads `research/data/derived/` only; `robustness` is `null` and the section hides if `robustness.json` is missing.
- Dev server: `bun install && bun run dev` (from `dashboard/`).
- Build: `bun run build`, preview with `bun run preview`.
- Deploy: `vercel deploy --prod --yes` from `dashboard/` (project `container-nowcast`).
- Copy `docs/figures/social-preview.png` to `public/social-preview.png` for the link preview.
