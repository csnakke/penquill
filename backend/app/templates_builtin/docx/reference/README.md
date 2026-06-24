# Reference Template

`reference_template.docx` is a cheat-sheet for DOCX template designers.
It documents every placeholder, loop syntax, conditional, filter, and custom-field pattern
available in PenQuill templates.

## Regenerating

If the placeholder list changes, regenerate the file:

```bash
cd backend/app/templates_builtin/docx/reference
python3 generate_reference.py
```

Then rebuild the backend image so the new file is included.

## Download

Users download the reference via:
- **Settings → Report Templates → Download Reference** (global button)
- **Per-template "Reference" action** on any DOCX template card
- **API:** `GET /api/v1/report-templates/reference-download`
