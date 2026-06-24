"""Template upload, extraction, validation, and storage service."""
import os
import shutil
import uuid
import zipfile
from pathlib import Path
from typing import Optional

import yaml
from fastapi import HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from app.models.report_template import ReportTemplate
from app.services.manifest_validator import validate_manifest_file, validate_manifest_dict
from app.utils.files import ensure_dir


def validate_template(template_path: str) -> tuple[bool, list[str]]:
    """
    Validate an extracted template directory.
    Returns (ok, list_of_errors).
    """
    errors: list[str] = []

    if not os.path.isdir(template_path):
        return False, [f"Template path is not a directory: {template_path}"]

    manifest_path = os.path.join(template_path, "manifest.yaml")
    ok, errs = validate_manifest_file(manifest_path)
    errors.extend(errs)

    if ok:
        with open(manifest_path) as f:
            manifest = yaml.safe_load(f)
        template_file = manifest.get("template_file", "")
        full_template_path = os.path.join(template_path, template_file)
        if not os.path.exists(full_template_path):
            errors.append(f"Template file '{template_file}' listed in manifest not found")

    return len(errors) == 0, errors


async def upload_template(file: UploadFile, db: Session) -> ReportTemplate:
    """
    Process an uploaded .zip template package:
    1. Extract to a temp dir
    2. Validate manifest
    3. Move to the templates_dir
    4. Create DB record
    """
    template_id = uuid.uuid4()
    tmp_dir = os.path.join(settings.templates_dir, f"_tmp_{template_id}")
    dest_dir = os.path.join(settings.templates_dir, str(template_id))

    ensure_dir(settings.templates_dir)
    ensure_dir(tmp_dir)

    try:
        # Write the zip to a temp file
        zip_path = os.path.join(tmp_dir, "upload.zip")
        content = await file.read()
        with open(zip_path, "wb") as f:
            f.write(content)

        # Extract
        extract_dir = os.path.join(tmp_dir, "extracted")
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(extract_dir)
        except zipfile.BadZipFile:
            raise HTTPException(status_code=400, detail="Uploaded file is not a valid zip archive")

        # If the zip contains a single top-level directory, use it
        entries = os.listdir(extract_dir)
        if len(entries) == 1 and os.path.isdir(os.path.join(extract_dir, entries[0])):
            extract_dir = os.path.join(extract_dir, entries[0])

        # Validate
        ok, errors = validate_template(extract_dir)
        if not ok:
            raise HTTPException(
                status_code=422,
                detail={"message": "Template validation failed", "errors": errors},
            )

        # Load manifest
        manifest_path = os.path.join(extract_dir, "manifest.yaml")
        with open(manifest_path) as f:
            manifest = yaml.safe_load(f)

        # Move to final location
        shutil.copytree(extract_dir, dest_dir)

        # Optional preview image
        preview_image_path = None
        for ext in ("preview.png", "preview.jpg", "preview.jpeg"):
            candidate = os.path.join(dest_dir, ext)
            if os.path.exists(candidate):
                preview_image_path = candidate
                break

        # Create DB record
        db_template = ReportTemplate(
            id=template_id,
            name=manifest["name"],
            format=manifest["format"],
            version=str(manifest["version"]),
            path=dest_dir,
            manifest=manifest,
            is_builtin=False,
            is_active=True,
            preview_image_path=preview_image_path,
        )
        db.add(db_template)
        db.commit()
        db.refresh(db_template)
        return db_template

    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def load_builtin_templates(db: Session) -> None:
    """
    Load built-in templates bundled with the app (app/templates_builtin/) into the DB.
    Scans both docx/ and pdf/ subdirectories for manifest.yaml files.
    """
    existing = db.query(ReportTemplate).filter(ReportTemplate.is_builtin == True).count()
    if existing > 0:
        return

    # Built-in templates live next to this package: app/templates_builtin/
    builtin_root = Path(__file__).parent.parent / "templates_builtin"
    if not builtin_root.is_dir():
        return

    # Gather all subdirectories under docx/ and pdf/ that contain a manifest.yaml
    candidate_dirs: list[Path] = []
    for fmt_dir in builtin_root.iterdir():
        if not fmt_dir.is_dir():
            continue
        for entry in fmt_dir.iterdir():
            if entry.is_dir() and (entry / "manifest.yaml").exists():
                candidate_dirs.append(entry)

    for entry_path in candidate_dirs:
        try:
            manifest_path = entry_path / "manifest.yaml"
            with open(manifest_path) as f:
                manifest = yaml.safe_load(f)
            preview_image_path = None
            for ext in ("preview.png", "preview.jpg"):
                candidate = entry_path / ext
                if candidate.exists():
                    preview_image_path = str(candidate)
                    break
            db_template = ReportTemplate(
                name=manifest["name"],
                format=manifest["format"],
                version=str(manifest.get("version", "1.0")),
                path=str(entry_path),
                manifest=manifest,
                is_builtin=True,
                is_active=True,
                preview_image_path=preview_image_path,
            )
            db.add(db_template)
        except Exception:
            pass  # Skip broken built-in templates

    db.commit()
