<div align="center">

# Resume & Keyword ATS Matcher Utility

### Privacy-First, 100% Offline Windows Desktop ATS Resume Optimization Studio

![Windows 10/11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=for-the-badge&logo=windows11&logoColor=white)
![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-14B8A6?style=for-the-badge&logo=python&logoColor=white)
![100% Offline Privacy](https://img.shields.io/badge/Privacy-100%25%20Offline-10B981?style=for-the-badge&logo=shield&logoColor=white)
![Weighted ATS Scoring](https://img.shields.io/badge/Scoring-Weighted%20ATS%20%2B%20TF--IDF-F59E0B?style=for-the-badge)
![PyInstaller & Inno Setup](https://img.shields.io/badge/Packaging-PyInstaller%20%26%20Inno%20Setup-F43F5E?style=for-the-badge)
![License: MIT](https://img.shields.io/badge/License-MIT-3F3A5E?style=for-the-badge)

</div>

---

## Why This Exists (Real-World Impact)

Modern Applicant Tracking Systems (ATS) filter out a huge share of qualified candidates before a human recruiter ever sees their resume—often because of missing high-priority technical keywords, alias mismatches (`k8s` vs. `Kubernetes`), or hidden PDF multi-column layout traps that scramble text reading order.

Most online ATS checkers lock scans behind \$30–\$50/month SaaS paywalls and require uploading your personal contact details and career history to third-party cloud servers.

**Resume & Keyword ATS Matcher Utility** solves both problems:
- **Zero PII Uploads:** Every PDF, DOCX, TXT, and Job Description is parsed and scored **100% locally** on your Windows machine.
- **Unlimited Scans & Live Tweaking:** Edit your resume text right inside the studio and click **Run ATS Scan** to watch your score and keyword coverage update in real time.
- **Actionable, Explainable Diagnostics:** Instead of an opaque percentage, you get exact JD context sentences, tailored placement advice, a 7-point structural formatting audit, and ready-to-share CSV/Markdown action plans.

---

## Key Features

- **Weighted Multi-Factor ATS Scoring Engine**
  - Combines categorized keyword coverage (`Hard Skills`, `Tools & Platforms`, `Certifications`, `Soft Skills`, and `Domain Terms`) with pure-Python smoothed **TF-IDF Cosine Similarity**.
  - Resolves common technical aliases automatically (e.g., `k8s` → `Kubernetes`, `postgres` → `PostgreSQL`, `cicd` → `CI/CD`, `ml` → `Machine Learning`, `restful apis` → `REST API`).
- **Multi-Format Document Parsing & PDF Multi-Column Trap Detection**
  - Parses `.pdf` (via `PyMuPDF`), `.docx` (paragraphs + tables via `python-docx`), `.txt`, and `.md`, or directly pasted text.
  - Inspects PDF block bounding boxes to flag side-by-side multi-column layouts that break legacy ATS parsers.
- **Filterable Keyword Gap Matrix & JD Context Inspector**
  - Filter extracted keywords by **Status** (`MISSING`, `PARTIAL`, `MATCHED`), **Category**, or live search.
  - Click any row to view the exact sentence from the Job Description where the keyword appears along with a concrete placement tip.
- **7-Point Structural ATS Formatting Audit**
  - Deterministic checks for `CONTACT_EMAIL`, `CONTACT_PHONE`, `PROFILE_LINK`, `STANDARD_HEADERS`, `QUANTIFIED_IMPACT` (3+ measurable KPIs), `WORD_COUNT_RANGE` (200–1100 words), and `SINGLE_COLUMN_SAFE`.
- **Highlighted ATS Text Inspector**
  - Side-by-side read-only JD and Resume viewers highlighting matched keywords in **Emerald**, partial matches in **Amber**, and missing JD keywords in **Coral**.
- **A/B Multi-Resume Variant Comparator**
  - Select 2+ local resume files and rank them side-by-side against the same target Job Description by Overall ATS Score, Hard Skill Coverage, and Top Missing Keywords.
- **Dual Report Exporters**
  - **Keyword Gap CSV (`.csv`)**: UTF-8-SIG spreadsheet ready for Excel.
  - **Tailoring Action Plan (`.md`)**: Prioritized Markdown checklist covering Score Summary, High-Impact Missing Keywords, Structural Fixes, and Confirmed Matches.
- **Bespoke Royal Plum-Slate & Coral-Teal High-DPI Windows Studio**
  - Crisp native Windows 10/11 Tkinter/TTK interface with custom Canvas circular score gauge, 4 KPI breakdown cards, and built-in **Demo Resume & JD** pack for instant first-launch testing.

---

## Architecture & Directory Tree

```text
resume-ats-matcher/
├── .env.example                    # Configurable scoring weights & word-count bounds
├── pyproject.toml                  # Package metadata, runtime & dev dependencies, pytest config
├── requirements.txt                # Core offline runtime dependencies
├── run_local.bat                   # One-click Windows local setup & launcher
├── build_windows.spec              # PyInstaller single-file Windows GUI executable spec
├── assets/
│   └── app_icon.ico                # Multi-resolution (16/32/48/256px) Plum-Slate/Teal icon
├── installer/
│   └── setup.iss                   # Inno Setup 6 Windows Installer configuration
├── scripts/
│   ├── generate_icon.py            # Programmatic Pillow multi-resolution icon generator
│   ├── build_exe.bat               # Automated test -> icon -> PyInstaller build pipeline
│   └── build_installer.bat         # End-to-end EXE + Inno Setup installer builder (with fallback)
├── src/
│   ├── main.py                     # Windows High-DPI entry point
│   ├── models/
│   │   └── ats_models.py           # Strongly-typed dataclasses & enums
│   ├── utils/
│   │   ├── config.py               # .env loader & ~/.resume_ats_matcher/ state directory
│   │   ├── taxonomy.py             # Curated offline skill taxonomy, aliases & stopwords
│   │   └── logger.py               # Rotating file logger & GUI status queue handler
│   ├── core/
│   │   ├── document_parser.py      # PDF/DOCX/TXT parser + multi-column trap detector
│   │   ├── keyword_extractor.py    # Categorized n-gram extractor + JD context snippets
│   │   ├── ats_scorer.py           # Weighted ATS scorer, TF-IDF cosine & variant comparator
│   │   ├── structure_auditor.py    # 7-point deterministic structural ATS auditor
│   │   └── report_exporter.py      # UTF-8-SIG CSV & Markdown Action Plan exporters
│   └── gui/
│       ├── styles.py               # Royal Plum-Slate & Coral-Teal TTK theme
│       ├── app.py                  # Main studio shell, dual input panes & comparator dialog
│       └── components/
│           ├── toolbar.py          # Grouped Documents / Analysis / Export action bar
│           ├── score_dashboard.py  # Custom Canvas circular ring gauge & 4 KPI cards
│           ├── keyword_matrix.py   # Filterable Treeview + JD context & tip card
│           └── audit_preview.py    # 7-point structural checklist + highlighted text viewers
└── tests/
    ├── conftest.py                 # Synthetic PDF (1-col & 2-col), DOCX, TXT & JD fixtures
    ├── test_document_parser.py     # Multi-format parsing & multi-column trap tests
    ├── test_keyword_and_scorer.py  # N-gram, alias, TF-IDF & variant ranking tests
    └── test_auditor_and_export.py  # 7-point auditor & CSV/Markdown export tests
```

---

## Quickstart Guide (4 Options)

### Option 1: Windows Installer (End Users)
1. Download `ResumeAtsMatcher_Setup.exe` from the repository's **GitHub Releases** page (or build it via Option 4).
2. Run the installer to add Start Menu & optional Desktop shortcuts plus standard Windows Control Panel uninstall support.
3. Launch **Resume & Keyword ATS Matcher Utility** and click **✨ Load Demo Resume & JD** to explore immediately.

### Option 2: One-Click Local Source Launcher (`run_local.bat`)
1. Clone this repository:
   ```bat
   git clone https://github.com/aniket296/resume-ats-matcher.git
   cd resume-ats-matcher
   ```
2. Double-click `run_local.bat` (or run it from Command Prompt). It automatically creates `.venv`, installs `requirements.txt`, ensures `assets\app_icon.ico` exists, and launches the studio.

### Option 3: Developer Terminal Setup
```powershell
git clone https://github.com/aniket296/resume-ats-matcher.git
cd resume-ats-matcher
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m src.main
```

### Option 4: Rebuilding the Standalone `.exe` & Windows Installer
- **Standalone Portable Executable (`dist\ResumeAtsMatcher.exe`):**
  ```bat
  scripts\build_exe.bat
  ```
  Runs the full `pytest` suite, refreshes `assets\app_icon.ico`, and compiles `dist\ResumeAtsMatcher.exe` with PyInstaller.
- **Full Windows Setup Installer (`dist_installer\ResumeAtsMatcher_Setup.exe`):**
  ```bat
  scripts\build_installer.bat
  ```
  Builds the standalone `.exe` first, then compiles `installer\setup.iss` if [Inno Setup 6](https://jrsoftware.org/isdl.php) (`ISCC.exe`) is installed (or exits gracefully with clear instructions if not installed).

---

## ATS Scoring Formula & Best-Practice Guide

### Weighted Multi-Factor Formula
The overall ATS score (clamped to `0.0% – 100.0%`) blends four distinct signals:

| Factor | Default Weight | What It Measures |
| :--- | :---: | :--- |
| **Hard Skills** | `45%` | Weighted coverage of core engineering/domain skills (`Python`, `SQL`, `System Design`, `REST API`, `CI/CD`, etc.) |
| **Tools & Certifications** | `25%` | Weighted coverage of platforms, frameworks, and credentials (`Docker`, `Kubernetes`, `AWS`, `PostgreSQL`, `CISSP`, `PMP`, etc.) |
| **Soft Skills & Domain Terms** | `15%` | Coverage of leadership/collaboration traits and specialized JD acronyms (`HIPAA`, `SOC2`, `Stakeholder Management`) |
| **TF-IDF Semantic Fit** | `15%` | Pure-Python smoothed TF-IDF cosine similarity across all non-stopword resume and JD tokens |

- **Score Readiness Tiers:**
  - `>= 75%` — **STRONG MATCH** (Emerald)
  - `50% – 74.9%` — **MODERATE MATCH** (Amber)
  - `< 50%` — **NEEDS TAILORING** (Coral)

### Practical Resume Tailoring Tips
1. **Use a Single-Column Layout:** Avoid two-column sidebars and nested tables in PDFs so ATS parsers read your experience top-to-bottom without scrambling lines.
2. **Mirror Canonical Terms & Aliases Naturally:** Include the exact phrasing used in the target Job Description (e.g., `Kubernetes (k8s)`, `PostgreSQL`) inside both your Skills list and Experience bullets.
3. **Quantify Every Major Bullet:** Aim for at least 3–6 concrete metrics (`%` improvements, `$` savings, latency/throughput numbers, team or user scale).
4. **Stay Within Optimal Length:** Keep most resumes between `200` and `1,100` words (configurable in `.env` via `MIN_RESUME_WORDS` and `MAX_RESUME_WORDS`).

---

## Tech Stack & Testing

| Layer | Technology |
| :--- | :--- |
| Language & Runtime | Python 3.11+ (100% offline, zero external API calls) |
| Desktop UI | Native Windows Tkinter / TTK (`clam` theme, High-DPI aware) |
| Document Parsing | `PyMuPDF` (PDF text + bounding-box layout analysis), `python-docx` |
| Icon & Assets | `Pillow` (programmatic multi-resolution `.ico` generation) |
| Configuration | `python-dotenv` (`.env` overrides + `~/.resume_ats_matcher/app.log`) |
| Testing | `pytest` (unit tests with synthetic PDF/DOCX/TXT fixtures) |
| Distribution | `PyInstaller` (`.exe`) & `Inno Setup 6` (`ResumeAtsMatcher_Setup.exe`) |

Run the automated test suite anytime:
```powershell
.\.venv\Scripts\pytest.exe -v
```

---

## License

Released under the **MIT License**.
