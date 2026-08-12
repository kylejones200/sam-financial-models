#!/usr/bin/env python
"""Generate docs/api-reference.md from the live FastAPI schema.

The previous docs were written by hand and drifted until they described features
the code did not have. This derives every endpoint and field from the pydantic
models, and `tests/test_docs.py` fails if the committed file falls out of date.

Usage:
    uv run python scripts/generate_api_docs.py          # rewrite the file
    uv run python scripts/generate_api_docs.py --check  # exit 1 if stale
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

from app.main import app  # noqa: E402

OUTPUT = REPO_ROOT / "docs" / "api-reference.md"
TYPES_OUTPUT = REPO_ROOT / "frontend" / "src" / "types.ts"

# The frontend names its interfaces slightly differently from the pydantic models.
TS_MODELS = {
    "PPASingleOwnerRequest": "SingleOwnerRequest",
    "PPASingleOwnerResponse": "SingleOwnerResponse",
    "PPASingleOwnerSolveRequest": "SingleOwnerSolveRequest",
    "PPASingleOwnerSolveResponse": "SingleOwnerSolveResponse",
    "CommunitySolarRequest": "CommunitySolarRequest",
    "CommunitySolarResponse": "CommunitySolarResponse",
    "MerchantRequest": "MerchantRequest",
    "MerchantResponse": "MerchantResponse",
    "LeveragedFlipRequest": "LeveragedFlipRequest",
    "LeveragedFlipResponse": "LeveragedFlipResponse",
    "AllEquityFlipRequest": "AllEquityFlipRequest",
    "AllEquityFlipResponse": "AllEquityFlipResponse",
    "SaleLeasebackRequest": "SaleLeasebackRequest",
    "SaleLeasebackResponse": "SaleLeasebackResponse",
    "ResidentialRequest": "ResidentialRequest",
    "ResidentialResponse": "ResidentialResponse",
    "CommercialRequest": "CommercialRequest",
    "CommercialResponse": "CommercialResponse",
    "ThirdPartyRequest": "ThirdPartyRequest",
    "ThirdPartyResponse": "ThirdPartyResponse",
    "SolveRequest": "SolveRequest",
    "SolveResponse": "SolveResponse",
}

HEADER = """# API Reference

*Generated from the FastAPI schema by `scripts/generate_api_docs.py`. Do not edit
by hand -- run `uv run python scripts/generate_api_docs.py` after changing a model.*

Every endpoint takes a JSON body and returns JSON. Field constraints below are
enforced by the API: a request that violates one gets a `422` with the offending
field named, rather than a result computed from bad inputs.

"""


def _type_name(schema: Dict[str, Any]) -> str:
    """Render a JSON-schema fragment as a short type name."""
    if "anyOf" in schema:
        parts = [_type_name(s) for s in schema["anyOf"] if s.get("type") != "null"]
        nullable = any(s.get("type") == "null" for s in schema["anyOf"])
        rendered = " | ".join(dict.fromkeys(parts)) or "any"
        return f"{rendered}?" if nullable else rendered
    if "const" in schema:
        return repr(schema["const"])
    if "enum" in schema:
        return " | ".join(repr(v) for v in schema["enum"])
    if schema.get("type") == "array":
        return f"list[{_type_name(schema.get('items', {}))}]"
    return {
        "number": "float",
        "integer": "int",
        "boolean": "bool",
        "string": "str",
    }.get(schema.get("type", ""), schema.get("type") or "any")


def _constraints(schema: Dict[str, Any]) -> str:
    bits = []
    for key, label in (
        ("minimum", "≥"),
        ("exclusiveMinimum", ">"),
        ("maximum", "≤"),
        ("exclusiveMaximum", "<"),
    ):
        if key in schema:
            bits.append(f"{label} {schema[key]}")
    return ", ".join(bits)


def _default(schema: Dict[str, Any], required: bool) -> str:
    if required:
        return "**required**"
    if "default" not in schema:
        return ""
    default = schema["default"]
    if isinstance(default, list) and len(default) > 8:
        return f"list of {len(default)}"
    return f"`{default}`"


def _render_model(name: str, schemas: Dict[str, Any]) -> str:
    model = schemas[name]
    required = set(model.get("required", []))
    lines = ["| Field | Type | Default | Constraints | Description |",
             "|---|---|---|---|---|"]
    for field, spec in model.get("properties", {}).items():
        description = (spec.get("description") or "").replace("\n", " ").replace("|", "\\|")
        lines.append(
            f"| `{field}` | {_type_name(spec)} | {_default(spec, field in required)} "
            f"| {_constraints(spec)} | {description} |"
        )
    return "\n".join(lines)


def build() -> str:
    schema = app.openapi()
    schemas = schema["components"]["schemas"]
    out = [HEADER]

    for path, methods in sorted(schema["paths"].items()):
        for method, operation in methods.items():
            if method != "post":
                continue
            out.append(f"## `POST {path}`\n")
            summary = (operation.get("description") or "").strip()
            if summary:
                out.append(f"{summary}\n")

            body = operation.get("requestBody", {})
            ref = (
                body.get("content", {})
                .get("application/json", {})
                .get("schema", {})
                .get("$ref", "")
            )
            if ref:
                model_name = ref.rsplit("/", 1)[-1]
                out.append(f"### Request — `{model_name}`\n")
                out.append(_render_model(model_name, schemas) + "\n")

            response_ref = (
                operation.get("responses", {})
                .get("200", {})
                .get("content", {})
                .get("application/json", {})
                .get("schema", {})
                .get("$ref", "")
            )
            if response_ref:
                model_name = response_ref.rsplit("/", 1)[-1]
                out.append(f"### Response — `{model_name}`\n")
                out.append(_render_model(model_name, schemas) + "\n")

    out.append("## `GET /health`\n\nReturns `{\"status\": \"ok\"}`.\n")
    out.append("## `GET /`\n\nReturns the service banner and the list of endpoints.\n")
    return "\n".join(out)


def _ts_type(schema: Dict[str, Any]) -> str:
    if "anyOf" in schema:
        parts = [_ts_type(s) for s in schema["anyOf"] if s.get("type") != "null"]
        nullable = any(s.get("type") == "null" for s in schema["anyOf"])
        rendered = " | ".join(dict.fromkeys(parts)) or "unknown"
        return f"{rendered} | null" if nullable else rendered
    if "const" in schema:
        return repr(schema["const"]).replace("'", "'")
    if "enum" in schema:
        return " | ".join(
            f"'{v}'" if isinstance(v, str) else str(v) for v in schema["enum"]
        )
    if schema.get("type") == "array":
        inner = _ts_type(schema.get("items", {}))
        return f"({inner})[]" if "|" in inner else f"{inner}[]"
    return {
        "number": "number",
        "integer": "number",
        "boolean": "boolean",
        "string": "string",
    }.get(schema.get("type", ""), "unknown")


def build_types() -> str:
    """Emit frontend/src/types.ts from the same schema the API serves.

    types.ts was hand-maintained and had fallen behind the models, so the UI could
    not express fields the API accepted.
    """
    schemas = app.openapi()["components"]["schemas"]
    lines = [
        "// Generated from the FastAPI schema by scripts/generate_api_docs.py.",
        "// Do not edit by hand -- run `uv run python scripts/generate_api_docs.py`.",
        "",
    ]
    for model_name, ts_name in TS_MODELS.items():
        model = schemas[model_name]
        required = set(model.get("required", []))
        lines.append(f"export interface {ts_name} {{")
        for field, spec in model.get("properties", {}).items():
            optional = "" if field in required else "?"
            description = (spec.get("description") or "").replace("\n", " ").strip()
            if description:
                lines.append(f"  /** {description} */")
            lines.append(f"  {field}{optional}: {_ts_type(spec)}")
        lines.append("}")
        lines.append("")

    lines.append(
        "export type ModelId =\n"
        "  | 'single-owner'\n  | 'community-solar'\n  | 'merchant'\n"
        "  | 'leveraged-flip'\n  | 'all-equity-flip'\n  | 'sale-leaseback'\n"
        "  | 'residential'\n  | 'commercial'\n  | 'third-party'"
    )
    lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="exit 1 if a file is stale")
    args = parser.parse_args()

    targets = [(OUTPUT, build()), (TYPES_OUTPUT, build_types())]

    if args.check:
        stale = [
            path for path, generated in targets
            if (path.read_text() if path.exists() else "") != generated
        ]
        if stale:
            for path in stale:
                print(f"{path.relative_to(REPO_ROOT)} is out of date; regenerate it.")
            return 1
        print("Generated files are up to date.")
        return 0

    for path, generated in targets:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(generated)
        print(f"Wrote {path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
