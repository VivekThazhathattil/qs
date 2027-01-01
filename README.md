# Arivozhukku (qs)
Sources of the study site, built and deployed by GitHub Actions (`.github/workflows/pages.yml`).
- `chapters/*.tex`: chapters 1-45 (chapters 42-45 are generated from `notes/papers/*.tex` by `scripts/assemble_papers.py`; edit the fragments).
- `figures/`: figure PDFs; `notes/`: corrections and paper-fragment sources and coverage maps.
- `web/`: converter (`convert/build_model.py`), renderer (`render.py`), templates and static assets.
Local build: `cd web && npm ci`, then `python scripts/assemble_papers.py && python web/convert/build_model.py && python web/render.py`; output in `site/`.
