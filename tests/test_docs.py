"""Guards that keep the documentation honest.

The docs previously described features the code did not have (payback, capacity
payments, residential structures) because nothing tied them to the models. These
tests fail when that starts happening again.
"""
import subprocess
import sys
from pathlib import Path

import pytest

from app.main import app

REPO_ROOT = Path(__file__).resolve().parent.parent
DOCS = REPO_ROOT / "docs"


def test_api_reference_is_not_stale():
    """docs/api-reference.md is generated; regenerate it after changing a model."""
    result = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "generate_api_docs.py"), "--check"],
        capture_output=True,
        text=True,
        cwd=REPO_ROOT,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_every_model_field_is_documented():
    """An undocumented field is an undocumented modelling decision."""
    schemas = app.openapi()["components"]["schemas"]
    undocumented = [
        f"{name}.{field}"
        for name, spec in schemas.items()
        if name not in {"HTTPValidationError", "ValidationError"}
        for field, value in spec.get("properties", {}).items()
        if not value.get("description")
    ]
    assert not undocumented, f"missing descriptions: {undocumented}"


def test_every_endpoint_appears_in_the_api_reference():
    reference = (DOCS / "api-reference.md").read_text()
    for path, methods in app.openapi()["paths"].items():
        if "post" in methods:
            assert f"`POST {path}`" in reference, path


@pytest.mark.parametrize("page", sorted(p.name for p in DOCS.glob("*.md")))
def test_docs_pages_are_in_the_mkdocs_nav(page):
    """A page outside the nav is invisible on the built site."""
    nav = (REPO_ROOT / "mkdocs.yml").read_text()
    assert page in nav, f"{page} is not listed in mkdocs.yml nav"


# Shrunk as features landed: retail bill savings, capacity payments and ancillary
# markets all moved from this list into the code. What remains is genuinely absent.
UNIMPLEMENTED_CLAIMS = [
    "shared savings",
    "depreciation recapture",
    "transferability",
]


@pytest.mark.parametrize("page", sorted(p.name for p in DOCS.glob("*.md")))
def test_docs_do_not_promise_unimplemented_features(page):
    """These appear in no endpoint. If one is implemented, delete it from this list."""
    text = (DOCS / page).read_text().lower()
    # A page may name a feature as long as the same line marks it absent.
    NEGATIONS = ("not implemented", "not supported", "not modelled", "not modeled", "no ")
    for claim in UNIMPLEMENTED_CLAIMS:
        for line in text.splitlines():
            if claim in line:
                assert any(negation in line for negation in NEGATIONS), (
                    f"{page} mentions '{claim}' without marking it absent: {line.strip()!r}"
                )


# ----- Frontend coverage -----

FRONTEND_SRC = REPO_ROOT / "frontend" / "src"
REQUEST_MODELS = [
    "PPASingleOwnerRequest",
    "MerchantRequest",
    "CommunitySolarRequest",
    "LeveragedFlipRequest",
    "AllEquityFlipRequest",
    "SaleLeasebackRequest",
    "ResidentialRequest",
    "CommercialRequest",
    "ThirdPartyRequest",
]


@pytest.mark.parametrize("model_name", REQUEST_MODELS)
def test_every_request_field_is_reachable_from_the_ui(model_name):
    """A field the API accepts but no form can set is a feature nobody can use.

    15 of 48 single-owner fields were unreachable before, including the TOU and
    hourly revenue modes and the PBI and salvage inputs.
    """
    components = [p.read_text() for p in FRONTEND_SRC.rglob("*.tsx")]
    markup = "\n".join(components)
    fields = app.openapi()["components"]["schemas"][model_name]["properties"]
    unreachable = [f for f in fields if f not in markup]
    assert not unreachable, f"{model_name} fields with no UI: {unreachable}"


def test_generated_types_cover_every_model():
    types_file = (FRONTEND_SRC / "types.ts").read_text()
    assert "Do not edit by hand" in types_file
    for interface in ("SingleOwnerRequest", "SingleOwnerResponse", "SingleOwnerSolveResponse"):
        assert f"export interface {interface} " in types_file
