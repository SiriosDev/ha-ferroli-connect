"""Error-code catalogue discovery and loading."""

import json
from pathlib import Path
from typing import Any

from .const import ERROR_CODE_MODEL_NONE

ERROR_CODES_DIR = Path(__file__).parent / "error_codes"


def _catalogue_paths() -> dict[str, Path]:
    paths = {}
    for path in sorted(ERROR_CODES_DIR.glob("*/*.json")):
        if path.stem in paths:
            raise ValueError(f"Duplicate error-code model name: {path.stem}")
        paths[path.stem] = path
    return paths


def error_code_model_options(
    include_none: bool = True,
) -> list[dict[str, str]]:
    """Return selector options using catalogue names and manufacturer folders."""
    options = []
    if include_none:
        options.append(
            {"value": ERROR_CODE_MODEL_NONE, "label": "None / Third Party"}
        )

    for model, path in _catalogue_paths().items():
        with path.open(encoding="utf-8-sig") as file:
            catalogue = json.load(file)
        name = catalogue.get("name") if isinstance(catalogue, dict) else None
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Missing error-code catalogue name: {path}")
        options.append(
            {"value": model, "label": f"{path.parent.name} - {name}"}
        )
    return options


def load_error_code_catalogue(model: str) -> dict[str, Any]:
    """Load one supported model catalogue by its filename stem."""
    path = _catalogue_paths().get(model)
    if path is None:
        raise ValueError(f"Unsupported error-code model: {model}")
    with path.open(encoding="utf-8-sig") as file:
        return json.load(file)
