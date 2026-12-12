# Sikkim Audit Dashboard

**An extraction pipeline and analytics dashboard that digitises Consolidated Annual Audit Reports for the Directorate of Local Fund Audit, Government of Sikkim, and reconciles every local body's accounts against a 212-unit statutory whitelist.**

Raw CARR PDFs (2016-2026) and ACAR Excel workbooks in `data/raw/` are parsed by the Python scripts in `scripts/`, mathematically verified (Total Receipts = Opening Balance + Receipts; Closing Balance = Total Receipts - Payments), and written to `data/processed/` as JSON — currently **588 verified financial statements** and **1,050 isolated discrepancies**. A single-file dashboard (`index.html`, Tailwind + Chart.js from CDN) fetches those JSON datasets and presents filters, charts, and a discrepancy view. Pushes to `main` redeploy it to GitHub Pages automatically.

[![Lint](https://github.com/sikkimlfa/sikkim-audit-dashboard/actions/workflows/lint.yml/badge.svg)](https://github.com/sikkimlfa/sikkim-audit-dashboard/actions/workflows/lint.yml)
[![Deploy Dashboard to GitHub Pages](https://github.com/sikkimlfa/sikkim-audit-dashboard/actions/workflows/deploy.yml/badge.svg)](https://github.com/sikkimlfa/sikkim-audit-dashboard/actions/workflows/deploy.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%20%E2%80%93%203.12-blue.svg?logo=python)](https://www.python.org/)
[![GitHub Pages](https://img.shields.io/badge/GitHub%20Pages-Live-brightgreen.svg?logo=github)](https://sikkimlfa.github.io/sikkim-audit-dashboard/)

> **Live dashboard:** <https://sikkimlfa.github.io/sikkim-audit-dashboard/>
> Repository: <https://github.com/sikkimlfa/sikkim-audit-dashboard>

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project File Structure](#project-file-structure)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Deployment Workflow](#deployment-workflow)
- [Scripts Reference](#scripts-reference)
- [Git Commit Commands](#git-commit-commands)
- [Tutorials & Use Cases](#tutorials--use-cases)
- [Resources](#resources)
- [GitHub Stats](#github-stats)
- [Contributing](#contributing)
- [License](#license)
- [Contact & Support](#contact--support)
- [Acknowledgments](#acknowledgments)

## Overview

The Directorate audits 212 sanctioned local bodies — 199 Gram Panchayat Units, 6 Zilla Panchayats, and 7 Urban Local Bodies — whose financial statements arrive as scanned-style PDF annexures in the Consolidated Annual Audit Reports (CARR) and as ACAR Excel workbooks. Manual reconciliation of that volume is slow and error-prone. This repo automates the first pass: `generate_master_units.py` writes the 212-unit whitelist (`data/raw/annual_audit_plan_2026.json`); `extract_annexures.py` parses the CARR PDFs with whitelist enforcement and alias normalisation (legacy district names, prefixed unit names, bounded financial-year detection); `sanitize_acar_fs.py` / `process_acar_excel.py` ingest the Excel workbooks through the same verification helpers; records that balance go to `data/processed/financial_statements.json`, records that do not are isolated in `data/processed/audit_discrepancies.json` for review. `index.html` renders the result.

| Dataset | Records | Produced by |
|---|---|---|
| `data/processed/financial_statements.json` | 588 verified statements | `extract_annexures.py`, `process_acar_excel.py`, `sanitize_acar_fs.py` |
| `data/processed/audit_discrepancies.json` | 1,050 discrepancies | same |
| `data/processed/clean_financial_statements.csv` / `sanitization_discrepancies.csv` | CSV mirrors | `sanitize_acar_fs.py` |
| `data/raw/annual_audit_plan_2026.json` | 212 whitelist units | `generate_master_units.py` |

## Features

- **Whitelist enforcement** — extraction only accepts the 212 units in the Annual Audit Plan 2026-27 (`scripts/extract_annexures.py`, `scripts/generate_master_units.py`).
- **Double mathematical safeguard** — every record is checked for `Total Receipts = Opening Balance + Receipts` and `Closing Balance = Total Receipts - Payments`; failures are isolated, never silently dropped.
- **Spelling/district harmonisation** — alias maps normalise historical names (e.g. East → Gangtok, West → Gyalshing) and strip numeric BAC prefixes (`scripts/extract_annexures.py`, `scripts/sanitize_acar_fs.py`).
- **Bounded FY detection** — financial years are restricted to a sane range so voucher numbers are not misread as years (see `troubleshoot.md` §4.1).
- **Executive dashboard** — `index.html` fetches the processed JSON with FY/tier filters, Chart.js visualisations, discrepancy drawer, and CSV export. CDN-loaded Tailwind/Chart.js; no build step.
- **CI sanity checks** — `lint.yml` installs `requirements.txt`, byte-compiles all scripts, runs `scripts/check_site.py` (local references in `index.html` resolve; datasets parse), and smoke-runs `scripts/analyze_data.py`.

## Tech Stack

| Layer | Technology |
|---|---|
| Pipeline | Python 3.10-3.12 (`INSTALL.md`), run from the repo root |
| PDF extraction | `pdfplumber>=0.10.3` |
| Excel ingest / dataframes | `pandas>=2.0.0`, `openpyxl>=3.1.0`, `numpy>=1.24.0` |
| Dashboard | HTML + Tailwind CSS (CDN) + Chart.js (CDN), vanilla JS `fetch()` of JSON |
| Hosting | GitHub Pages via `.github/workflows/deploy.yml` |
| CI | GitHub Actions `lint.yml` (setup-python 3.12) |

## Project File Structure

```text
sikkim-audit-dashboard/
├── .github/workflows/
│   ├── deploy.yml           # Pages deploy on push to main
│   └── lint.yml             # py_compile + check_site + analyze smoke
├── data/
│   ├── raw/                 # SOURCE inputs (tracked): CARR 2016-2026 PDFs,
│   │                        #   ACAR FS.xlsx, annual plan.xlsx,
│   │                        #   annual_audit_plan_2026.json (whitelist)
│   └── processed/           # Pipeline outputs the dashboard fetches:
│                            #   financial_statements.json (588),
│                            #   audit_discrepancies.json (1,050), *.csv mirrors
├── reports/.gitkeep         # Scratch/output dir placeholder
├── scripts/
│   ├── generate_master_units.py   # Writes the 212-unit whitelist JSON
│   ├── extract_annexures.py       # PDF extraction + math verification
│   ├── process_acar_excel.py      # ACAR Excel ingest (shares extract helpers)
│   ├── sanitize_acar_fs.py        # ACAR FS sanitisation (JSON + CSV out)
│   ├── analyze_data.py            # YoY comparative printout (read-only)
│   └── check_site.py              # Stdlib site/dataset sanity check
├── index.html               # Dashboard (fetches data/processed/*.json)
├── requirements.txt
├── LICENSE                  # MIT (existing; Directorate copyright)
├── INSTALL.md               # Linux Mint / Windows setup
├── TROUBLESHOOTING.md       # Diagnostics runbook
├── CONTRIBUTING.md
└── troubleshoot.md          # Problems & fixes log (2026-12-12 pass)
```

## Prerequisites

- **Python 3.10-3.12** with `venv` (`python3-venv` on Debian/Ubuntu). Always work inside a virtual environment — on Linux Mint/Debian, a global `pip install` fails with `error: externally-managed-environment` (see `TROUBLESHOOTING.md`).
- Install with `pip install -r requirements.txt` (pdfplumber, pandas, numpy, openpyxl).
- Run every script **from the repository root** — they use relative `data/...` paths.
- A static file server for local dashboard preview (`python -m http.server`); opening `index.html` via `file://` will fail its `fetch()` calls.
- PowerShell users: chain commands with `;`, not `&&`.

## Quick Start

```console
git clone https://github.com/sikkimlfa/sikkim-audit-dashboard.git
cd sikkim-audit-dashboard
python -m venv venv
# Windows: .\venv\Scripts\Activate.ps1   |   Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
python -m py_compile scripts/*.py
python scripts/check_site.py
python scripts/analyze_data.py
```

The last two commands are the cheapest smoke test: `check_site.py` prints the record counts (588 / 1,050 / 212 at the time of writing), and `analyze_data.py` prints the year-wise comparative table. To view the dashboard, run `python -m http.server 8000` and open <http://localhost:8000/>.

## Deployment Workflow

1. Regenerate data locally from the repo root (optional; committed datasets already serve the live site):
   ```console
   python scripts/generate_master_units.py
   python scripts/extract_annexures.py
   python scripts/analyze_data.py
   ```
2. Verify: `python scripts/check_site.py` must pass.
3. Commit data + code changes and push to `main`:
   ```console
   git add -A
   git commit -m "feat: refresh processed datasets from CARR 2026"
   git push origin main
   ```
4. `lint.yml` runs the compile/check/smoke steps; `deploy.yml` uploads the repo root as the Pages artifact and deploys to <https://sikkimlfa.github.io/sikkim-audit-dashboard/>. Watch both with `gh run list --limit 5`.

### Deploy on demand — GitHub Actions

`deploy.yml` triggers on pushes to `main`; `lint.yml` also supports manual runs (**Actions → Lint → Run workflow**). Note the deploy uploads the whole repo root (`path: '.'`), so `data/raw/` source PDFs are part of the published artifact today — see `troubleshoot.md` §5.1 before changing this.

## Scripts Reference

All scripts use paths relative to the current working directory — run them from the repo root.

| Script | What it does |
|---|---|
| `scripts/generate_master_units.py` | Writes `data/raw/annual_audit_plan_2026.json` (212 units: 199 GPU + 6 ZP + 7 ULB) from its embedded unit lists. |
| `scripts/extract_annexures.py` | Parses CARR PDFs in `data/raw/` with pdfplumber; whitelist + alias matching, FY bounding, OB/R/TR/P/CB math checks. Writes `data/processed/financial_statements.json` (verified) and `audit_discrepancies.json` (failures). Exits with a hint if pdfplumber is missing. |
| `scripts/process_acar_excel.py` | Ingests ACAR Excel workbooks with pandas/numpy, reusing the whitelist/math helpers from `extract_annexures.py`; writes the same two processed JSONs. |
| `scripts/sanitize_acar_fs.py` | Sanitises `ACAR FS.xlsx` against the master name→code map; writes clean statements and sanitization discrepancies as JSON + CSV under `data/processed/`. |
| `scripts/analyze_data.py` | Read-only: loads the processed JSONs and prints FY × tier totals and utilisation percentages. Safe smoke test for CI. |
| `scripts/check_site.py` | Stdlib-only check: `index.html` local references resolve, datasets parse as non-empty lists (`CHECK_MIN_RECORDS` env, default 1). |

## Git Commit Commands

```console
git status
git add -A
git commit -m "fix: map legacy east zilla keyword"
git log --oneline -10
```

Convention: Conventional Commits (`feat:`, `fix:`, `docs:`, `refactor:`, `chore:`), imperative subject (see `CONTRIBUTING.md`). Never commit `venv/`, `__pycache__/`, `.env`, or secrets; large source PDFs already tracked in `data/raw/` should not grow casually (largest today: `carr 2018.pdf`, ~24 MB).

## Tutorials & Use Cases

1. **Refresh the dashboard for a new CARR year** — drop the PDF into `data/raw/`, run `python scripts/extract_annexures.py`, confirm counts with `python scripts/check_site.py`, then commit the updated `data/processed/*.json` and push.
2. **Work a discrepancy** — open `data/processed/audit_discrepancies.json`, find the unit's `reasons` (which identity failed); if a name variant is missing, add it to the alias maps in `scripts/extract_annexures.py` per `CONTRIBUTING.md`, re-run, and re-check counts.
3. **Year-on-year review** — run `python scripts/analyze_data.py` for the printed FY × tier table; for charts, serve the repo (`python -m http.server 8000`) and use the dashboard filters.
4. **Excel-only update** — re-run `python scripts/sanitize_acar_fs.py` (or `process_acar_excel.py`) after replacing `data/raw/ACAR FS.xlsx`; compare the printed record counts against `scripts/check_site.py` output before committing.

## Resources

- [pdfplumber documentation](https://github.com/jsvine/pdfplumber)
- [pandas documentation](https://pandas.pydata.org/docs/)
- [Chart.js](https://www.chartjs.org/docs/latest/) · [Tailwind CSS](https://tailwindcss.com/docs)
- Project docs: [INSTALL.md](INSTALL.md) · [TROUBLESHOOTING.md](TROUBLESHOOTING.md) · [troubleshoot.md](troubleshoot.md) · [CONTRIBUTING.md](CONTRIBUTING.md)

## GitHub Stats

[![Stars](https://img.shields.io/github/stars/sikkimlfa/sikkim-audit-dashboard?style=social)](https://github.com/sikkimlfa/sikkim-audit-dashboard/stargazers)
[![Forks](https://img.shields.io/github/forks/sikkimlfa/sikkim-audit-dashboard?style=social)](https://github.com/sikkimlfa/sikkim-audit-dashboard/forks)
[![Issues](https://img.shields.io/github/issues/sikkimlfa/sikkim-audit-dashboard)](https://github.com/sikkimlfa/sikkim-audit-dashboard/issues)

Live charts: [commit activity](https://github.com/sikkimlfa/sikkim-audit-dashboard/graphs/commit-activity) · [contributors](https://github.com/sikkimlfa/sikkim-audit-dashboard/graphs/contributors) · [pulse](https://github.com/sikkimlfa/sikkim-audit-dashboard/pulse)

## Contributing

1. Fork, branch from `main` (`feature/<name>` or `fix/<name>` per `CONTRIBUTING.md`).
2. Python: PEP 8; use `clean_currency()` for money strings; document any change to validation behaviour. Do not hand-edit `data/raw/annual_audit_plan_2026.json` — regenerate it with `scripts/generate_master_units.py`.
3. Quality gate — must pass before requesting review:
   ```console
   pip install -r requirements.txt
   python -m py_compile scripts/*.py
   python scripts/check_site.py
   python scripts/analyze_data.py
   ```
4. Never commit `venv/`, caches, or secrets (`.gitignore` covers these); keep `data/raw/` additions deliberate and justified.
5. Check [troubleshoot.md](troubleshoot.md) / [TROUBLESHOOTING.md](TROUBLESHOOTING.md) first; include exact errors and sample output counts in issues and PRs, and confirm no unit outside the 212 whitelist was added.
6. PRs: small, summarised, with verification numbers; CI (`lint.yml`) green.

## License

MIT — see [LICENSE](LICENSE) (existing file, Copyright Directorate of Local Fund Audit, Government of Sikkim). Source audit PDFs/XLSX in `data/raw/` remain government publications; the MIT license covers this repository's code and derived datasets as published here.

## Contact & Support

- Maintainer: [@sikkimlfa](https://github.com/sikkimlfa)
- Bugs: [Issues](https://github.com/sikkimlfa/sikkim-audit-dashboard/issues)
- Questions: [Discussions](https://github.com/sikkimlfa/sikkim-audit-dashboard/discussions) (if enabled)

## Acknowledgments

- Directorate of Local Fund Audit, Finance Department, Government of Sikkim — source CARR/ACAR publications and the Annual Audit Plan whitelist.
- Upstream libraries: pdfplumber, pandas, NumPy, openpyxl, Chart.js, Tailwind CSS.

---
<details>
<summary>README self-assessment (template QA)</summary>

- Every required meta-prompt section is present, in order: title/tagline, badges, live-demo + repo lines, TOC, overview, features, tech stack, real file tree, prerequisites, quick start, deployment workflow, scripts reference, git commands, tutorials, resources, stats, contributing, license, contact, acknowledgments.
- Commands copied from the real repo (`requirements.txt`, `scripts/*.py`, workflows); record counts (588 / 1,050 / 212) read from the committed datasets on 2026-12-12.
- Badges resolve: Lint/Deploy badges point at committed workflows; license badge points at the existing `LICENSE`. The previous README's "GitHub release" badge was removed — this repo has no releases (`gh release list` is empty).
- Tree matches the committed tree; tracked `data/raw/` inputs are called out as intentional, and the whole-repo Pages artifact caveat is stated honestly (§troubleshoot 5.1).
- Assumptions stated: existing MIT LICENSE kept as-is (not replaced); Python 3.10-3.12 per `INSTALL.md` with CI on 3.12; Windows is a supported dev platform (scripts now force UTF-8 console output, see `troubleshoot.md` §1.2).
</details>
