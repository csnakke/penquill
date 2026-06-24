<div align="center">

# 🖋️ PenQuill

**Penetration Test Report Automation**

Write findings in a rich markdown editor, manage engagements, and export polished **DOCX** and **PDF** reports — with full template customization and optional AI assistance (Claude / OpenAI).

![Status](https://img.shields.io/badge/status-active-success)
![License](https://img.shields.io/badge/license-MIT-blue)
![Backend](https://img.shields.io/badge/backend-FastAPI-009688)
![Frontend](https://img.shields.io/badge/frontend-React%2018-61dafb)
![Database](https://img.shields.io/badge/db-PostgreSQL%2016-336791)
![Docker](https://img.shields.io/badge/deploy-Docker%20Compose-2496ED)

</div>

---

## Table of Contents

- [What is PenQuill?](#what-is-penquill)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [Usage](#usage)
- [AI Assistance](#ai-assistance)
- [Template System](#template-system)
- [REST API](#rest-api)
- [Development](#development)
- [Backup & Restore](#backup--restore)
- [Project Structure](#project-structure)
- [Security Notes](#security-notes)
- [FAQ](#faq)
- [License](#license)

---

## What is PenQuill?

PenQuill is a **self-hostable** web application that turns the tedious part of penetration testing — writing the report — into a fast, repeatable workflow. You manage projects (engagements), document findings with a WYSIWYG markdown editor (screenshots, tables, code blocks), score them with a built-in CVSS v3.1 calculator, and export a branded report as a real Word document or a print-ready PDF.

It's designed to run on your own infrastructure with a single `docker compose up` — your client data never leaves your network.

> **Single-user, trusted-network tool.** PenQuill is built to run on a workstation or an internal/VPN-only host. The dashboard loads directly without a login screen. Do **not** expose it to the public internet without putting it behind your own authenticating reverse proxy (see [Security Notes](#security-notes)).

---

## Features

- 📝 **Rich markdown editor** — TipTap-based WYSIWYG with image upload, tables, code blocks, links, and formatting that round-trips to both DOCX and PDF.
- 📁 **Project & finding management** — Organize findings per engagement; reorder, set status (`open` / `vulnerable` / `fixed`), and track affected assets.
- 📚 **Reusable finding library** — Save common findings as templates and clone them into any project.
- 🎯 **CVSS v3.1 calculator** — Live base-score computation with severity auto-fill from the vector string.
- 🎨 **Custom report templates** — Upload your own DOCX or HTML/CSS templates; declare extra fields via `manifest.yaml` and they appear automatically in the editor.
- 🧩 **Dynamic custom fields** — Per-project and per-finding fields defined entirely by your template.
- 🤖 **Optional AI assistance** — Claude or OpenAI to improve text, draft descriptions / impact / remediation, and generate executive summaries.
- 📄 **DOCX export** — `docxtpl` Jinja2-style placeholders inside real Word documents, with table loops, inline screenshots, rich text, and an auto-updating table of contents.
- 🖨️ **PDF export** — HTML/CSS → PDF via WeasyPrint with cover page, TOC, running headers/footers, and paged-media styling.
- 🏷️ **Per-project branding** — Logo, primary/secondary colors, classification banner, and footer text injected into every export.
- 🐳 **One-command deploy** — Docker Compose brings up the database, API, and web UI together.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React 18, TypeScript, Vite, TailwindCSS, TipTap, React Router, Zustand, React Hook Form, Axios |
| Backend | FastAPI, SQLAlchemy 2, Alembic, Pydantic v2 (Python 3.12) |
| Database | PostgreSQL 16 |
| DOCX export | `docxtpl` + `python-docx` |
| PDF export | Jinja2 + WeasyPrint |
| AI | Anthropic SDK (Claude) / OpenAI SDK |
| Infra | Docker Compose, Nginx (serves the built frontend) |

---

## Architecture

```
                    ┌──────────────────────────────┐
   Browser ───────▶ │  frontend  (Nginx + React)   │  :8080
                    └──────────────┬───────────────┘
                                   │  /api/v1/*  (proxied)
                    ┌──────────────▼───────────────┐
                    │   backend  (FastAPI)         │  :8000
                    │   • REST API + auth          │
                    │   • CVSS, AI, exports        │
                    │   • DOCX / PDF rendering     │
                    └──────┬───────────────┬───────┘
                           │               │
              ┌────────────▼───┐   ┌───────▼─────────────┐
              │ PostgreSQL 16  │   │ Volumes             │
              │ (projects,     │   │ • templates_data    │
              │  findings,     │   │ • assets_data       │
              │  settings)     │   │   (logos/uploads)   │
              └────────────────┘   └─────────────────────┘
```

The frontend container serves the compiled SPA and proxies `/api` calls to the backend. The backend persists structured data in PostgreSQL and stores uploaded templates/assets on named Docker volumes. Both export engines (DOCX and PDF) build from a single shared template context, so the same data renders consistently in either format.

---

## Quick Start

**Prerequisites:** [Docker](https://docs.docker.com/get-docker/) and Docker Compose v2.

```bash
# 1. Get the code
git clone https://github.com/<your-org>/penquill.git
cd penquill

# 2. Create your environment file
cp .env.example .env
#    Then edit .env — at minimum set a strong SECRET_KEY:
#    openssl rand -hex 32

# 3. Build and start everything
docker compose up -d --build

# 4. Open the app
#    http://localhost:8080
```

That's it — the database migrates itself on first boot. Open **http://localhost:8080** and start a project.

To stop:

```bash
docker compose down          # stop (data is kept in volumes)
docker compose down -v       # stop AND delete all data ⚠️
```

---

## Configuration

All configuration is via environment variables in `.env` (copy from `.env.example`).

| Variable | Default | Description |
|---|---|---|
| `POSTGRES_USER` | `penquill` | PostgreSQL username |
| `POSTGRES_PASSWORD` | `changeme` | PostgreSQL password — **change this** |
| `POSTGRES_DB` | `penquill` | PostgreSQL database name |
| `POSTGRES_HOST` | `db` | DB host (the compose service name) |
| `POSTGRES_PORT` | `5432` | DB port |
| `SECRET_KEY` | — | App signing key — **set this** (`openssl rand -hex 32`) |
| `JWT_ALGORITHM` | `HS256` | Token signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Access token lifetime |
| `REFRESH_TOKEN_EXPIRE_DAYS` | `7` | Refresh token lifetime |
| `BACKEND_CORS_ORIGINS` | `http://localhost:8080` | Allowed CORS origin(s) |
| `ADMIN_USER` / `ADMIN_PASSWORD` | `admin` / `changeme` | Seed user created on first boot |
| `AI_PROVIDER` | `claude` | `claude` or `openai` |
| `ANTHROPIC_API_KEY` | — | Anthropic key (if using Claude) |
| `ANTHROPIC_MODEL` | `claude-sonnet-4-5` | Claude model id |
| `OPENAI_API_KEY` | — | OpenAI key (if using OpenAI) |
| `OPENAI_MODEL` | `gpt-4o` | OpenAI model id |
| `TEMPLATES_DIR` | `/data/templates` | Container path for template storage |
| `ASSETS_DIR` | `/data/assets` | Container path for asset storage |
| `MAX_UPLOAD_SIZE_MB` | `25` | Max upload size |

> 🔒 The `.env` file is git-ignored. AI keys are read from the environment only and are **never** stored in the database. Always change `SECRET_KEY` and the `changeme` passwords before any real use.

---

## Usage

Once the app is running at **http://localhost:8080**:

1. **Create a project** — From the dashboard or **Projects → New**, give it a client name, scope, methodology, and dates. Any custom project fields your report template declares appear here automatically.

2. **Add findings** — Inside a project, **Add Finding**. For each finding:
   - Write the **description**, **impact**, **steps to reproduce**, **recommendation**, and **references** in the markdown editor. Paste or upload screenshots inline.
   - Use the **CVSS v3.1 calculator** to build a vector — the score and severity fill in automatically.
   - List **affected assets** and set a **status** (`open` / `vulnerable` / `fixed`).
   - Optionally click the **AI** actions to draft or improve any field.

3. **Reuse common findings** — Save a finding to the **Finding Library** (`/finding-templates`), then clone it into future projects to avoid re-writing boilerplate.

4. **Set branding** — Per project, upload a logo and set colors, classification, and footer text.

5. **Choose a report template** — Under **Report Templates** (`/report-templates`), use the built-in default or upload your own DOCX/PDF template (see [Template System](#template-system)). You can download a reference template to start from.

6. **Export** — Generate a **DOCX** or **PDF**. Findings are automatically sorted by severity (Critical → Info) and then by CVSS score, with severity counts and an updatable table of contents filled in.

**Frontend routes:** `/` (dashboard) · `/projects` · `/projects/:id` · `/projects/:id/edit` · `/projects/:id/findings/:fid` · `/finding-templates` · `/report-templates` · `/settings`.

---

## AI Assistance

AI is **entirely optional** — PenQuill works fully without it. To enable it, set `AI_PROVIDER` and the matching API key in `.env`:

```env
# Claude (default)
AI_PROVIDER=claude
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-sonnet-4-5

# …or OpenAI
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o
```

Available actions (exposed in the editor and via `/api/v1/ai/*`):

| Action | Endpoint | What it does |
|---|---|---|
| Improve text | `POST /ai/improve-text` | Polishes selected text against an instruction |
| Suggest description | `POST /ai/suggest-description` | Drafts a finding description |
| Suggest impact | `POST /ai/suggest-impact` | Drafts the business/technical impact |
| Suggest remediation | `POST /ai/suggest-remediation` | Drafts remediation guidance |
| Executive summary | `POST /ai/exec-summary` | Generates a project executive summary |
| Rewrite | `POST /ai/rewrite` | Rewrites text in a given tone/style |

---

## Template System

Templates are `.zip` archives containing a `manifest.yaml` plus the template file(s). PenQuill ships with built-in DOCX and PDF defaults, and a downloadable **reference template** you can use as a starting point.

### DOCX template structure

```
my-template.zip
├── manifest.yaml
├── template.docx      # Word file with docxtpl placeholders
└── preview.png        # optional
```

### PDF template structure

```
my-template.zip
├── manifest.yaml
├── report.html        # Jinja2 HTML template
├── report.css         # Paged-media CSS (WeasyPrint)
└── preview.png        # optional
```

### `manifest.yaml` schema

```yaml
name: "My Template"
description: "..."
version: "1.0.0"
format: "docx"               # or "pdf"
template_file: "template.docx"

custom_project_fields:
  - id: reference_number
    label: "Reference Number"
    type: text               # text | textarea | number | date | select | table | markdown
    required: false

custom_finding_fields:
  - id: owasp_category
    label: "OWASP Category"
    type: text

severity_scheme:             # optional override of labels/colors
  - { id: critical, label: "Critical", color: "#dc2626" }
```

### Available placeholders (DOCX)

```jinja
{{ project.name }}            {{ project.client_name }}
{{ project.start_date }}      {{ project.end_date }}
{{ project.executive_summary }}
{{ project.scope }}           {{ project.methodology }}
{{ project.custom.<field_id> }}

{{ branding.primary_color }}  {{ branding.footer_text }}
{{ branding.classification }}

{{ counts.critical }} {{ counts.high }} {{ counts.medium }}
{{ counts.low }}      {{ counts.info }} {{ counts.total }}

{%tr for finding in findings %}
  {{ finding.title }}          {{ finding.severity_label }}
  {{ finding.cvss_score }}     {{ finding.cvss_vector }}
  {{ finding.description }}     {{ finding.impact }}
  {{ finding.recommendation }} {{ finding.references }}
  {{ finding.affected_assets | join(", ") }}
  {{ finding.custom.<field_id> }}
  {{ loop.index }}
{%tr endfor %}
```

PDF (HTML) templates receive the same context, plus `_html` variants of rich fields (e.g. `finding.description_html`) for full formatting. Findings are pre-sorted by severity then CVSS score.

---

## REST API

Interactive docs are auto-generated and available when the backend is running:

- **Swagger UI** — `http://localhost:8080/api/docs`
- **OpenAPI JSON** — `http://localhost:8080/api/openapi.json`

All routes are mounted under `/api/v1`:

| Prefix | Purpose |
|---|---|
| `/auth` | Login / token |
| `/projects` | Project CRUD |
| `/projects/{id}/findings` | Finding CRUD & reordering |
| `/finding-templates` | Reusable finding library |
| `/report-templates` | Upload/list DOCX & PDF templates |
| `/assets` | Image/logo upload & serving |
| `/projects/{id}/export` | Generate DOCX/PDF |
| `/branding` | Per-project branding |
| `/ai/*` | AI text assistance |
| `/cvss/calculate` | CVSS v3.1 scoring |
| `/settings` | App settings |

---

## Development

Run the database in Docker and the backend/frontend locally with hot reload:

```bash
# Database only
docker compose -f docker-compose.dev.yml up -d db

# Backend (Python 3.12)
cd backend
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000

# Frontend (Node 20)
cd frontend
npm install
npm run dev          # Vite dev server on http://localhost:5173
```

Or run the whole dev stack (with live-mounted source and reload) in containers:

```bash
docker compose -f docker-compose.dev.yml up
```

---

## Backup & Restore

All data lives in Docker named volumes and persists across restarts and `docker compose down` (without `-v`).

```bash
# Back up the database
docker exec penquill-db-1 pg_dump -U penquill penquill > backup.sql

# Restore the database
docker exec -i penquill-db-1 psql -U penquill penquill < backup.sql

# Back up uploaded templates and assets (logos/screenshots)
docker run --rm -v penquill_templates_data:/data -v "$(pwd)":/out \
  alpine tar czf /out/templates_backup.tar.gz /data
docker run --rm -v penquill_assets_data:/data -v "$(pwd)":/out \
  alpine tar czf /out/assets_backup.tar.gz /data
```

> Volume names follow the Compose project name (`penquill_*`); run `docker volume ls` to confirm.

---

## Project Structure

```
penquill/
├── docker-compose.yml          # Production stack
├── docker-compose.dev.yml      # Dev stack (hot reload)
├── .env.example                # Configuration template
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── api/                # Route handlers (projects, findings, ai, exports, …)
│   │   ├── models/             # SQLAlchemy models
│   │   ├── schemas/            # Pydantic schemas
│   │   ├── services/           # Business logic + AI providers
│   │   ├── exporters/          # DOCX & PDF rendering
│   │   │   └── helpers/        # TOC, images, markdown→docx, …
│   │   ├── templates_builtin/  # Default + reference templates
│   │   └── config.py
│   └── alembic/                # Database migrations
└── frontend/                   # React + TypeScript SPA
    └── src/
        ├── pages/              # Dashboard, ProjectDetail, FindingEdit, …
        ├── components/         # Editor, findings, layout, templates
        ├── api/                # Typed API clients
        └── stores/             # Zustand state
```

---

## Security Notes

- PenQuill is a **single-user, self-hosted** tool intended for a workstation or a private/internal network. The UI does not gate access behind a login.
- **Do not expose it directly to the internet.** If you need remote access, place it behind a reverse proxy that enforces authentication (e.g. basic auth, OAuth2 proxy, VPN, or mTLS).
- Secrets (`SECRET_KEY`, DB password) come from `.env`, which is git-ignored — always change the defaults.
- AI API keys are read from the environment only and are never written to the database.
- File uploads are constrained by a MIME-type whitelist, a configurable size limit, and path-traversal protection.
- Passwords (for the seed user) are hashed with bcrypt.

---

## FAQ

**Do I need an AI key to use it?**
No. AI features are optional; the app is fully functional without `ANTHROPIC_API_KEY` / `OPENAI_API_KEY`.

**Can I use my company's Word report template?**
Yes — wrap your `.docx` with a `manifest.yaml` in a zip and upload it under Report Templates. Use the docxtpl placeholders listed above.

**Where are screenshots and logos stored?**
On the `assets_data` Docker volume, served back through the API and embedded into exports.

**How are findings ordered in the report?**
Automatically by severity (Critical → Info), then by CVSS score descending within each severity.

**Does it support CVSS v4?**
The built-in calculator targets CVSS v3.1.

---

## License

[MIT](LICENSE)

<div align="center">
<sub>Built for pentesters who'd rather test than format Word documents.</sub>
</div>
