"""Validates manifest.yaml for uploaded report templates."""
import os
from typing import Optional

import yaml


REQUIRED_MANIFEST_KEYS = {"name", "version", "format", "template_file"}
VALID_FORMATS = {"docx", "pdf"}
VALID_FIELD_TYPES = {"text", "textarea", "number", "boolean", "date", "select", "multiselect", "table"}


def validate_manifest_dict(manifest: dict) -> list[str]:
    """Validate a parsed manifest dict. Returns list of error strings."""
    errors: list[str] = []

    # Required top-level keys
    for key in REQUIRED_MANIFEST_KEYS:
        if key not in manifest:
            errors.append(f"Missing required manifest field: '{key}'")

    # Format check
    fmt = manifest.get("format", "")
    if fmt and fmt not in VALID_FORMATS:
        errors.append(f"Invalid format '{fmt}'. Must be one of: {sorted(VALID_FORMATS)}")

    # version must be a string
    version = manifest.get("version")
    if version is not None and not isinstance(version, str):
        errors.append("'version' must be a string")

    # template_file should not be empty
    template_file = manifest.get("template_file", "")
    if not template_file:
        errors.append("'template_file' must not be empty")

    # Validate custom_project_fields and custom_finding_fields
    for section in ("custom_project_fields", "custom_finding_fields"):
        fields = manifest.get(section, [])
        if not isinstance(fields, list):
            errors.append(f"'{section}' must be a list")
            continue
        for idx, field in enumerate(fields):
            if not isinstance(field, dict):
                errors.append(f"'{section}[{idx}]' must be a dict")
                continue
            if "id" not in field:
                errors.append(f"'{section}[{idx}]' missing 'id'")
            if "label" not in field:
                errors.append(f"'{section}[{idx}]' missing 'label'")
            if "type" not in field:
                errors.append(f"'{section}[{idx}]' missing 'type'")
            elif field["type"] not in VALID_FIELD_TYPES:
                errors.append(
                    f"'{section}[{idx}].type' = '{field['type']}' is not valid. "
                    f"Must be one of: {sorted(VALID_FIELD_TYPES)}"
                )

    return errors


def validate_manifest_file(manifest_path: str) -> tuple[bool, list[str]]:
    """Load and validate a manifest.yaml file. Returns (ok, errors)."""
    errors: list[str] = []
    if not os.path.exists(manifest_path):
        return False, [f"manifest.yaml not found at {manifest_path}"]

    try:
        with open(manifest_path, "r") as f:
            manifest = yaml.safe_load(f)
    except yaml.YAMLError as e:
        return False, [f"Failed to parse manifest.yaml: {e}"]

    if not isinstance(manifest, dict):
        return False, ["manifest.yaml must be a YAML mapping (dict)"]

    errors = validate_manifest_dict(manifest)
    return len(errors) == 0, errors
