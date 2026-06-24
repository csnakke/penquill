# PenQuill — Installation Guide

## Prerequisites

- [Docker](https://docs.docker.com/get-docker/) (v24+)
- [Docker Compose](https://docs.docker.com/compose/install/) (v2.20+)

Verify both are installed:
```bash
docker --version
docker compose version
```

---

## 1. Get the project

Copy the `penquill/` folder to wherever you want to run it from, or clone the repo if it's in one.

---

## 2. Configure environment

```bash
cd penquill
cp .env.example .env
```

Open `.env` and set a secret key — everything else can stay as-is for local use:

```bash
# Generate a secure key and paste it in
openssl rand -hex 32
```

Replace the `SECRET_KEY=` value in `.env` with the output.

---

## 3. Start

```bash
docker compose up -d
```

First run takes a few minutes — it pulls images and builds the frontend. Subsequent starts are instant.

---

## 4. Open the app

**http://localhost:8080**

The dashboard loads directly. No login required.

---

## Stop / Start

```bash
# Stop (keeps all data)
docker compose stop

# Start again
docker compose up -d

# Stop and remove containers (data volumes are preserved)
docker compose down
```

---

## Updating after code changes

If you edit any source files, rebuild before starting:

```bash
docker compose build
docker compose up -d
```

---

## Data & Backups

All data lives in Docker named volumes — it persists across restarts and `docker compose down`.

```bash
# Backup database
docker exec penquill-db-1 pg_dump -U penquill penquill > backup.sql

# Restore database
docker exec -i penquill-db-1 psql -U penquill penquill < backup.sql

# Backup uploaded templates and assets
docker run --rm \
  -v penquill_templates_data:/data \
  -v $(pwd):/out \
  alpine tar czf /out/templates_backup.tar.gz /data

docker run --rm \
  -v penquill_assets_data:/data \
  -v $(pwd):/out \
  alpine tar czf /out/assets_backup.tar.gz /data
```

---

## AI Features (optional)

To enable AI writing assistance, add your API key to `.env`:

```bash
# For Claude (default)
ANTHROPIC_API_KEY=sk-ant-...

# For OpenAI
OPENAI_API_KEY=sk-...
```

Then restart:
```bash
docker compose restart backend
```

Switch between providers any time from **Settings** inside the app.
