# Troubleshooting — Sikkim Audit Dashboard

Every problem hit while building/running this pipeline and dashboard, with cause and the fix that shipped.
Read this before debugging — most traps are environment-specific and repeat.
For the pre-existing diagnostics runbook see [TROUBLESHOOTING.md](TROUBLESHOOTING.md); this file records the problems found during the 2026-12-12 repo-fix pass and later follow-ups.

---

## 1. Setup & environment

### 1.1 `ModuleNotFoundError: No module named 'numpy'` on a fresh install
- **Problem:** On a clean environment, after `pip install -r requirements.txt`, running `python scripts/sanitize_acar_fs.py` or `python scripts/process_acar_excel.py` fails with `ModuleNotFoundError: No module named 'numpy'`.
- **Cause:** Both scripts `import numpy as np` (lines 11-12), but `requirements.txt` only listed `pdfplumber`, `pandas`, and `openpyxl`. It worked on the maintainer's machine because numpy arrived transitively with a local pandas install.
- **Fix:** Added `numpy>=1.24.0` to `requirements.txt` (commit `fix(deps): add missing numpy dependency`). Rule: every direct import in `scripts/` must be a direct line in `requirements.txt`.

### 1.2 Windows console crash printing ₹ (`UnicodeEncodeError` / cp1252)
- **Problem:** On Windows PowerShell (cp1252 console), `python scripts/analyze_data.py` dies at the first table print:
  `UnicodeEncodeError: 'charmap' codec can't encode character '\u20b9' in position ...` (traceback ends in `encodings/cp1252.py`, called from `analyze_data.py` `print(header)`).
- **Cause:** The scripts print the rupee sign `₹` in headers and discrepancy reasons. Linux/CI consoles default to UTF-8; Windows consoles default to cp1252, which has no ₹ glyph.
- **Fix:** Each printing script now forces UTF-8 stdout at startup (commit `fix: force UTF-8 console output in pipeline scripts`):
  ```python
  if hasattr(sys.stdout, "reconfigure"):
      sys.stdout.reconfigure(encoding="utf-8")
  ```
  JSON outputs were already written with `encoding="utf-8"`, so data files are unchanged.

### 1.3 `error: externally-managed-environment` (PEP 668)
- **Problem:** `pip install -r requirements.txt` fails on Linux Mint/Debian with `error: externally-managed-environment`.
- **Cause:** The distro protects the system Python from global pip installs. (Seeded from `TROUBLESHOOTING.md`.)
- **Fix:** Always use a venv: `python3 -m venv venv`, activate it (`source venv/bin/activate`, or `.\venv\Scripts\Activate.ps1` on Windows), then `pip install -r requirements.txt`. Also see `pipx` misuse in `TROUBLESHOOTING.md` — pipx is for CLI apps, not libraries like pandas.

### 1.4 Machine-specific absolute paths in the setup docs
- **Problem:** `INSTALL.md` told Linux users to `cd /mnt/351095A642490756/lfa/Home/sikkim-audit-dashboard`; `CONTRIBUTING.md` had a leftover initialisation block with `cd /Home/sikkim-audit-dashboard` and empty `git config user.name ""` lines. Neither path exists on anyone else's machine.
- **Cause:** Docs written against one workstation's mount layout and never generalised.
- **Fix:** Replaced with `<path-to>/sikkim-audit-dashboard` placeholders and removed the initialisation scaffold from `CONTRIBUTING.md` (commit `docs: replace machine-specific paths in setup guides`). Paths in docs must be placeholders or relative — never a real user's mount/home directory.

## 2. Dependencies

### 2.1 CRLF line endings in `scripts/generate_master_units.py`
- **Problem:** `generate_master_units.py` was committed with CRLF endings (whole-file 276/276 diff on any touch); the other scripts were LF.
- **Cause:** Mixed editors/OSes committing without `.gitattributes` normalisation.
- **Fix:** Added `.gitattributes` (`*.sh text eol=lf`, `*.py text eol=lf`) and normalised the file to LF (commit `chore: normalize line endings in generate_master_units.py`). Verify with `git diff --numstat` before committing script edits — a whole-file diff means endings, not content.

## 3. Build & typecheck

### 3.1 Scripts only work from the repo root
- **Problem:** Running e.g. `python scripts/analyze_data.py` from any other directory prints `[!] Data file missing: ... Run extraction or sanitization first.` even though the data exists.
- **Cause:** All scripts use repo-root-relative paths (`Path("data/processed/financial_statements.json")`, etc.) with no `__file__`-based anchoring. `check_site.py` is the exception: it anchors to its own location.
- **Fix:** `cd` to the repo root before running any pipeline script (documented in README Prerequisites). Do not "fix" this by copying data into the working directory.

### 3.2 Dashboard blank when opened as `file://`
- **Problem:** Opening `index.html` directly from disk shows an empty dashboard; the browser console shows `fetch()` failures for `data/processed/financial_statements.json`.
- **Cause:** Browsers block `fetch()` of local files under the `file://` origin. The dashboard loads its datasets over HTTP by design.
- **Fix:** Serve the repo root: `python -m http.server 8000`, then open <http://localhost:8000/>. The live site works because GitHub Pages serves it over HTTPS.

## 4. Runtime

### 4.1 Financial year defaulting to nonsense years (`2080-81`, `2008-09`)
- **Problem:** Output JSON contained years far outside the audit range.
- **Cause:** The FY regex matched any 4-digit token (voucher numbers, codes). (Seeded from `TROUBLESHOOTING.md`.)
- **Fix:** Already shipped in `scripts/extract_annexures.py`: the pattern bounds the year, `re.search(r'\b(20(?:1[5-9]|2[0-5]))[-/"](\d{2,4})\b', text)`. Keep new regexes anchored/bounded the same way.

### 4.2 A unit in the PDF never appears in the output
- **Problem:** A local body visible in a CARR PDF is missing from `financial_statements.json`.
- **Cause:** Either the whitelist check rejected the name variant, or the record failed a math identity and was routed to `audit_discrepancies.json`. (Seeded from `TROUBLESHOOTING.md`.)
- **Fix:** Search `audit_discrepancies.json` for the unit and read its `reasons`; if the name variant is unrecognised, add the alias to `SPELLING_ALIASES`/`EXPLICIT_NAME_TO_CODE` in `scripts/extract_annexures.py`, re-run, and confirm counts with `python scripts/check_site.py`. Never add units outside the 212 whitelist.

## 5. Media / data pipeline

### 5.1 Pages deploy uploads the entire repo root
- **Problem:** `.github/workflows/deploy.yml` uploads `path: '.'` as the Pages artifact, so the published site includes `data/raw/` source PDFs (largest: `carr 2018.pdf`, ~24 MB), the Python scripts, and every doc — not just `index.html` + `data/processed/`.
- **Cause:** The deploy workflow was scaffolded to publish the repo as-is; nothing stages a minimal site directory.
- **Fix:** Not changed in the 2026-12-12 pass, deliberately: Pages for this repo has served from the branch, and re-staging the artifact without a staging test risked changing the live URL behaviour. If minimising the artifact later, stage `index.html` + `data/processed/` into a `_site/` dir in the workflow, deploy that, and verify the live dashboard + both JSON fetches still load before merging. Until then, treat everything in the repo as published.

## 6. QA & finishing

### 6.1 `check_site.py` count expectations on partial data
- **Problem:** `python scripts/check_site.py` fails with `... has N records, expected >= 1` after a deliberately partial/local run.
- **Cause:** The checker asserts each dataset is a non-empty list; the floor is parameterised, not derived from the actual data.
- **Fix:** Run against the committed datasets, or set the floor explicitly for partial runs: `CHECK_MIN_RECORDS=0 python scripts/check_site.py`. Never edit the checker to match one machine's data. Current committed counts: 588 verified, 1,050 discrepancies, 212 whitelist units.

## 7. Publishing & repo

### 7.1 Push denied under the wrong `gh` account (multi-account machines)
- **Problem:** `remote: Permission to sikkimlfa/sikkim-audit-dashboard.git denied to phuchungbhutia.` / `403` on push, despite believing `sikkimlfa` was the active account.
- **Cause:** The active `gh` account and the credential Git presents (credential helper / Windows Credential Manager cache) can disagree, and the active account can change between check and push.
- **Fix:** In **one** shell invocation: `gh auth switch --user sikkimlfa`, confirm `Active account: true` via `gh auth status`, set this clone's helper (`git config credential.https://github.com.helper "!gh auth git-credential"`), then push. Judge success by output text (`main -> main`), not `$LASTEXITCODE` — PowerShell surfaces native stderr as `NativeCommandError` even on success.

### 7.2 Old README badges/claims that did not resolve
- **Problem:** The previous README carried a "GitHub release" badge although the repo has no releases, leftover `[cite: …]` markers, and setup steps telling readers to `git init` a fresh scaffold instead of cloning.
- **Cause:** README generated as a blueprint before the repo existed and never reconciled with reality.
- **Fix:** README rewritten 2026-12-12 from the committed tree (see its self-assessment). Badges only for workflows/files that exist; commands copied from `requirements.txt`/`scripts/`/workflows.

---
*Last updated 2026-12-12 alongside the repo-fix pass (missing numpy dependency, UTF-8 console fix, path cleanup, lint CI, README rewrite). Add an entry whenever a problem costs more than 15 minutes to diagnose.*
