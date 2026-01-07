from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass(frozen=True)
class TemplateSchema:
    id: str
    name: str
    attributes: List[str]
    filename: str  # e.g., "laptop.json"


def _schemas_dir() -> Path:
    # services/ -> cms_template_builder/, then /schemas
    return Path(__file__).resolve().parents[1] / "schemas"


def list_templates() -> List[TemplateSchema]:
    """
    Scans cms_template_builder/schemas/*.json and returns template metadata for dropdowns.
    """
    templates: List[TemplateSchema] = []
    for fp in sorted(_schemas_dir().glob("*.json")):
        with fp.open("r", encoding="utf-8") as f:
            data = json.load(f)

        # Expecting one JSON object per file: {id, name, attributes[]}
        templates.append(
            TemplateSchema(
                id=str(data["id"]),
                name=str(data["name"]),
                attributes=list(data["attributes"]),
                filename=fp.name,
            )
        )

    # Sort by display name for a nicer dropdown
    templates.sort(key=lambda t: t.name.lower())
    return templates


def get_template_by_id(template_id: str) -> TemplateSchema:
    """
    Returns a single template schema by its id (e.g., "laptop").
    Raises ValueError if not found.
    """
    for t in list_templates():
        if t.id == template_id:
            return t
    raise ValueError(f"Template id not found: {template_id}")
