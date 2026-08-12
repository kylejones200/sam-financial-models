"""Compare model output against real NREL SAM runs.

Everything else in this suite proves the models are self-consistent: that LCOE
does not move with leverage, that taxes never go negative, that a MACRS table
recovers its basis. None of it proves the models agree with SAM.

This does — but only once someone drops a fixture built from an actual SAM run
into `tests/reference/`. Until then these tests skip, and that skip is the honest
state of the repo, not a passing grade.

See tests/reference/README.md for how to produce a fixture.
"""
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app

REFERENCE_DIR = Path(__file__).parent / "reference"

ENDPOINTS = {
    "single-owner": "/ppa/single-owner/compute",
    "merchant": "/ppa/merchant/compute",
    "community-solar": "/ppa/community-solar/compute",
    "leveraged-flip": "/ppa/leveraged-flip/compute",
    "all-equity-flip": "/ppa/all-equity-flip/compute",
    "sale-leaseback": "/ppa/sale-leaseback/compute",
}


def _fixtures():
    """Real fixtures only -- the .example.json template is not a SAM run."""
    return sorted(
        path
        for path in REFERENCE_DIR.glob("*.json")
        if not path.name.endswith(".example.json")
    )


def _fixture_ids():
    return [p.stem for p in _fixtures()] or ["none"]


def test_reference_fixtures_exist():
    """Fails loudly-as-a-skip so the gap stays visible in every test run."""
    if not _fixtures():
        pytest.skip(
            "No SAM reference fixtures in tests/reference/. The models are only "
            "verified against themselves until one is added -- see "
            "tests/reference/README.md."
        )


@pytest.mark.parametrize("fixture_path", _fixtures() or [None], ids=_fixture_ids())
def test_model_matches_sam(fixture_path):
    if fixture_path is None:
        pytest.skip("No SAM reference fixtures present.")

    fixture = json.loads(fixture_path.read_text())

    endpoint = ENDPOINTS.get(fixture["endpoint"])
    assert endpoint, f"{fixture_path.name}: unknown endpoint {fixture['endpoint']!r}"

    assert fixture.get("sam_version"), (
        f"{fixture_path.name}: record the SAM version the numbers came from"
    )

    response = TestClient(app).post(endpoint, json=fixture["inputs"])
    assert response.status_code == 200, (
        f"{fixture_path.name}: request rejected -- {response.text}"
    )
    result = response.json()

    failures = []
    for metric, spec in fixture["expected"].items():
        expected, tolerance = spec["value"], spec["tolerance"]
        if expected is None:
            failures.append(f"{metric}: fixture still has a null expected value")
            continue
        assert metric in result, f"{fixture_path.name}: model returns no {metric!r}"
        actual = result[metric]
        if actual is None:
            failures.append(f"{metric}: model returned null, SAM reported {expected}")
        elif abs(actual - expected) > tolerance:
            failures.append(
                f"{metric}: SAM {expected}, model {actual} "
                f"(off by {abs(actual - expected):.6g}, tolerance {tolerance})"
            )

    assert not failures, f"{fixture_path.name} disagrees with SAM:\n  " + "\n  ".join(failures)


def test_the_example_template_is_not_mistaken_for_a_fixture():
    """The template ships with null expectations; it must never be collected."""
    template = REFERENCE_DIR / "sam_single_owner.example.json"
    assert template.exists(), "the fixture template was removed"
    assert template not in _fixtures()
    assert json.loads(template.read_text())["sam_version"] is None
