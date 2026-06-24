# PenQuill — API Access Guide

All endpoints are available at `http://localhost:8080/api/v1`. No authentication required.

Interactive docs (Swagger UI) are available at `http://localhost:8080/api/docs` while the app is running.

---

## Table of Contents

1. [Projects](#1-projects)
2. [Findings](#2-findings)
3. [Finding Templates](#3-finding-templates)
4. [Report Templates](#4-report-templates)
5. [Assets (Screenshots)](#5-assets-screenshots)
6. [Branding](#6-branding)
7. [Export](#7-export)
8. [CVSS Calculator](#8-cvss-calculator)
9. [AI Assistance](#9-ai-assistance)
10. [Settings](#10-settings)
11. [Full Workflow Example](#11-full-workflow-example)

---

## 1. Projects

### List all projects
```bash
curl http://localhost:8080/api/v1/projects
```

### Get a single project
```bash
curl http://localhost:8080/api/v1/projects/<project_id>
```

### Create a project
```bash
curl -X POST http://localhost:8080/api/v1/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "External Penetration Test",
    "client_name": "Acme Corp",
    "start_date": "2026-05-01",
    "end_date": "2026-05-15",
    "status": "in_progress",
    "scope": "All externally facing infrastructure within 10.0.0.0/24",
    "executive_summary": "Critical vulnerabilities were identified...",
    "methodology": "OWASP Testing Guide v4.2"
  }'
```

**Status values:** `draft` | `in_progress` | `review` | `final`

### Update a project
```bash
curl -X PATCH http://localhost:8080/api/v1/projects/<project_id> \
  -H "Content-Type: application/json" \
  -d '{
    "status": "review",
    "executive_summary": "Updated summary..."
  }'
```

### Delete a project
```bash
curl -X DELETE http://localhost:8080/api/v1/projects/<project_id>
```

---

## 2. Findings

### List findings for a project
```bash
curl http://localhost:8080/api/v1/projects/<project_id>/findings
```

### Get a single finding
```bash
curl http://localhost:8080/api/v1/findings/<finding_id>
```

### Create a finding
```bash
curl -X POST http://localhost:8080/api/v1/projects/<project_id>/findings \
  -H "Content-Type: application/json" \
  -d '{
    "title": "SQL Injection in Login Form",
    "severity": "critical",
    "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H",
    "cvss_score": 9.8,
    "cvss_version": "3.1",
    "description": "The login endpoint is vulnerable to SQL injection via the username parameter.",
    "impact": "An attacker can extract all database contents and bypass authentication.",
    "steps_to_reproduce": "1. Navigate to /login\n2. Enter `admin'\''--` as the username\n3. Observe authentication bypass",
    "recommendation": "Use parameterised queries or a prepared statement library. Never concatenate user input into SQL strings.",
    "references": "https://owasp.org/www-community/attacks/SQL_Injection\nCVE-2021-12345",
    "affected_assets": ["https://target.com/login", "https://target.com/api/auth"],
    "status": "verified"
  }'
```

**Severity values:** `critical` | `high` | `medium` | `low` | `info`

**Status values:** `draft` | `verified` | `final`

### Update a finding
```bash
curl -X PATCH http://localhost:8080/api/v1/findings/<finding_id> \
  -H "Content-Type: application/json" \
  -d '{
    "status": "final",
    "recommendation": "Updated remediation steps..."
  }'
```

### Delete a finding
```bash
curl -X DELETE http://localhost:8080/api/v1/findings/<finding_id>
```

### Reorder findings
Controls the order findings appear in exported reports.
```bash
curl -X POST http://localhost:8080/api/v1/projects/<project_id>/findings/reorder \
  -H "Content-Type: application/json" \
  -d '{
    "order": [
      {"id": "<finding_id_1>", "order_index": 0},
      {"id": "<finding_id_2>", "order_index": 1},
      {"id": "<finding_id_3>", "order_index": 2}
    ]
  }'
```

---

## 3. Finding Templates

A library of reusable findings you can clone into any project.

### List all templates
```bash
curl http://localhost:8080/api/v1/finding-templates
```

Filter by severity:
```bash
curl "http://localhost:8080/api/v1/finding-templates?severity=critical"
```

### Get a single template
```bash
curl http://localhost:8080/api/v1/finding-templates/<template_id>
```

### Create a template
```bash
curl -X POST http://localhost:8080/api/v1/finding-templates \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Cross-Site Scripting (Reflected)",
    "severity": "high",
    "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:L/I:L/A:N",
    "cvss_score": 6.1,
    "description": "A reflected XSS vulnerability was identified...",
    "impact": "Allows execution of arbitrary JavaScript in victims browsers.",
    "steps_to_reproduce": "1. Inject `<script>alert(1)</script>` into the search parameter\n2. Observe alert box",
    "recommendation": "Encode all user-supplied output. Use a Content Security Policy.",
    "references": "https://owasp.org/www-community/attacks/xss/\nCWE-79",
    "tags": ["xss", "owasp-a3", "web"]
  }'
```

### Update a template
```bash
curl -X PATCH http://localhost:8080/api/v1/finding-templates/<template_id> \
  -H "Content-Type: application/json" \
  -d '{
    "recommendation": "Updated remediation...",
    "tags": ["xss", "owasp-a3", "web", "frontend"]
  }'
```

### Delete a template
```bash
curl -X DELETE http://localhost:8080/api/v1/finding-templates/<template_id>
```

---

## 4. Report Templates

Manage DOCX and PDF export templates.

### List all report templates
```bash
curl http://localhost:8080/api/v1/report-templates
```

Filter by format:
```bash
curl "http://localhost:8080/api/v1/report-templates?format=docx"
curl "http://localhost:8080/api/v1/report-templates?format=pdf"
```

### Get a single report template
```bash
curl http://localhost:8080/api/v1/report-templates/<template_id>
```

### Upload a custom template
The template must be a `.zip` archive containing a `manifest.yaml` and the template file.
```bash
curl -X POST http://localhost:8080/api/v1/report-templates/upload \
  -F "file=@/path/to/my-template.zip"
```

### Delete a template
Only non-built-in templates can be deleted.
```bash
curl -X DELETE http://localhost:8080/api/v1/report-templates/<template_id>
```

---

## 5. Assets (Screenshots)

Upload images to attach to findings or projects.

### Upload an asset
```bash
curl -X POST http://localhost:8080/api/v1/assets/upload \
  -F "file=@/path/to/screenshot.png" \
  -F "finding_id=<finding_id>" \
  -F "caption=Login page showing SQL error"
```

`finding_id` and `project_id` are both optional. The response includes a `url` field you can embed in markdown fields.

### Get an asset (binary)
```bash
curl http://localhost:8080/api/v1/assets/<asset_id> --output screenshot.png
```

### Delete an asset
```bash
curl -X DELETE http://localhost:8080/api/v1/assets/<asset_id>
```

---

## 6. Branding

Per-project branding injected into exported reports.

### Get branding for a project
```bash
curl http://localhost:8080/api/v1/projects/<project_id>/branding
```

### Set branding
```bash
curl -X PUT http://localhost:8080/api/v1/projects/<project_id>/branding \
  -H "Content-Type: application/json" \
  -d '{
    "primary_color": "#1a3a5c",
    "secondary_color": "#4a90a4",
    "footer_text": "Prepared by Security Team — Confidential",
    "classification": "CONFIDENTIAL",
    "header_text": "Penetration Test Report"
  }'
```

To attach a logo, first upload it as an asset and pass its `id` as `logo_asset_id`:
```bash
# 1. Upload logo
LOGO=$(curl -s -X POST http://localhost:8080/api/v1/assets/upload -F "file=@logo.png")
LOGO_ID=$(echo $LOGO | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")

# 2. Attach to branding
curl -X PUT http://localhost:8080/api/v1/projects/<project_id>/branding \
  -H "Content-Type: application/json" \
  -d "{\"logo_asset_id\": \"$LOGO_ID\"}"
```

---

## 7. Export

Generate a DOCX or PDF report for a project.

### Export as DOCX
```bash
curl -X POST http://localhost:8080/api/v1/projects/<project_id>/export \
  -H "Content-Type: application/json" \
  -d '{"format": "docx"}' \
  --output report.docx
```

### Export as PDF
```bash
curl -X POST http://localhost:8080/api/v1/projects/<project_id>/export \
  -H "Content-Type: application/json" \
  -d '{"format": "pdf"}' \
  --output report.pdf
```

### Export with a specific template
```bash
curl -X POST http://localhost:8080/api/v1/projects/<project_id>/export \
  -H "Content-Type: application/json" \
  -d '{"format": "docx", "template_id": "<template_id>"}' \
  --output report.docx
```

### View export history
```bash
curl http://localhost:8080/api/v1/projects/<project_id>/export-logs
```

---

## 8. CVSS Calculator

Calculate a CVSS v3.1 score from a vector string.

```bash
curl -X POST http://localhost:8080/api/v1/cvss/calculate \
  -H "Content-Type: application/json" \
  -d '{"vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H"}'
```

**Response:**
```json
{
  "score": 9.8,
  "severity": "critical",
  "metrics": {
    "AV": "N",
    "AC": "L",
    "PR": "N",
    "UI": "N",
    "S": "U",
    "C": "H",
    "I": "H",
    "A": "H"
  }
}
```

---

## 9. AI Assistance

Requires `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` set in `.env`.

### Improve arbitrary text
```bash
curl -X POST http://localhost:8080/api/v1/ai/improve-text \
  -H "Content-Type: application/json" \
  -d '{
    "text": "the app has sql injection and its bad",
    "instruction": "Rewrite this as a professional finding description"
  }'
```

### Suggest a finding description
```bash
curl -X POST http://localhost:8080/api/v1/ai/suggest-description \
  -H "Content-Type: application/json" \
  -d '{"finding_id": "<finding_id>"}'
```

### Suggest impact
```bash
curl -X POST http://localhost:8080/api/v1/ai/suggest-impact \
  -H "Content-Type: application/json" \
  -d '{"finding_id": "<finding_id>"}'
```

### Suggest remediation
```bash
curl -X POST http://localhost:8080/api/v1/ai/suggest-remediation \
  -H "Content-Type: application/json" \
  -d '{"finding_id": "<finding_id>"}'
```

### Draft executive summary
```bash
curl -X POST http://localhost:8080/api/v1/ai/exec-summary \
  -H "Content-Type: application/json" \
  -d '{"project_id": "<project_id>"}'
```

### Rewrite for audience
```bash
curl -X POST http://localhost:8080/api/v1/ai/rewrite \
  -H "Content-Type: application/json" \
  -d '{
    "text": "A heap buffer overflow in the TLS stack allows RCE...",
    "audience": "executive"
  }'
```

**Audience values:** `technical` | `executive`

---

## 10. Settings

### Get current settings
```bash
curl http://localhost:8080/api/v1/settings
```

### Update settings
```bash
curl -X PATCH http://localhost:8080/api/v1/settings \
  -H "Content-Type: application/json" \
  -d '{
    "ai_provider": "openai",
    "ai_model_openai": "gpt-4o"
  }'
```

**AI provider values:** `claude` | `openai`

---

## 11. Full Workflow Example

A complete script that creates a project, adds findings, and exports a PDF report.

```bash
#!/bin/bash
BASE="http://localhost:8080/api/v1"

# 1. Create project
PROJECT=$(curl -s -X POST $BASE/projects \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Web App Assessment — Acme Corp",
    "client_name": "Acme Corp",
    "start_date": "2026-05-01",
    "end_date": "2026-05-10",
    "status": "in_progress"
  }')
PROJECT_ID=$(echo $PROJECT | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "Created project: $PROJECT_ID"

# 2. Add a critical finding
FINDING=$(curl -s -X POST $BASE/projects/$PROJECT_ID/findings \
  -H "Content-Type: application/json" \
  -d '{
    "title": "SQL Injection in Login Form",
    "severity": "critical",
    "cvss_vector": "CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H",
    "cvss_score": 9.8,
    "description": "The login endpoint concatenates user input directly into SQL queries.",
    "impact": "Full database compromise and authentication bypass.",
    "steps_to_reproduce": "1. Enter admin'\''-- as username\n2. Observe bypass",
    "recommendation": "Use parameterised queries throughout the application.",
    "affected_assets": ["https://acme.com/login"],
    "status": "verified"
  }')
FINDING_ID=$(echo $FINDING | python3 -c "import sys,json; print(json.load(sys.stdin)['id'])")
echo "Created finding: $FINDING_ID"

# 3. Add a high finding
curl -s -X POST $BASE/projects/$PROJECT_ID/findings \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Reflected XSS in Search",
    "severity": "high",
    "cvss_score": 6.1,
    "description": "User input in the search parameter is reflected without encoding.",
    "recommendation": "HTML-encode all output. Implement a Content Security Policy.",
    "affected_assets": ["https://acme.com/search"],
    "status": "verified"
  }' > /dev/null

# 4. Set branding
curl -s -X PUT $BASE/projects/$PROJECT_ID/branding \
  -H "Content-Type: application/json" \
  -d '{
    "primary_color": "#1a3a5c",
    "footer_text": "Prepared by Security Team — CONFIDENTIAL",
    "classification": "CONFIDENTIAL"
  }' > /dev/null

# 5. Update executive summary
curl -s -X PATCH $BASE/projects/$PROJECT_ID \
  -H "Content-Type: application/json" \
  -d '{
    "executive_summary": "Two significant vulnerabilities were identified during this assessment, including a critical SQL injection vulnerability that allows full database compromise.",
    "status": "review"
  }' > /dev/null

# 6. Export PDF
curl -s -X POST $BASE/projects/$PROJECT_ID/export \
  -H "Content-Type: application/json" \
  -d '{"format": "pdf"}' \
  --output acme_report.pdf

echo "Report exported: acme_report.pdf"
```

---

## Response Codes

| Code | Meaning |
|---|---|
| `200` | Success |
| `201` | Created |
| `204` | Deleted (no content) |
| `400` | Bad request (invalid data) |
| `404` | Resource not found |
| `422` | Validation error (see `detail` field) |
| `500` | Server error |

## Tips

- All IDs are UUIDs — copy them from list responses.
- Markdown is accepted in `description`, `impact`, `steps_to_reproduce`, `recommendation`, `references`, `scope`, `executive_summary`, and `methodology` fields.
- The `custom_fields` object on projects and findings accepts any key/value pairs declared by the active report template's `manifest.yaml`.
- Dates use `YYYY-MM-DD` format.
- Export endpoints return binary file data — always use `--output filename.ext` with curl.
