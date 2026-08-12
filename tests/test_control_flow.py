"""Regression guards for the indentation/control-flow class of bug.

The repository's first commit had all Python flattened to a single space of
indent, so no file parsed. A later mechanical re-indent made the files parse but
nested every statement one level deeper than the last and never dedented. The
result: each compute function's `return` sat ~30 levels deep and was
unreachable, so every model silently returned None.

These tests assert the structural and behavioural properties that failure
violated, independent of the specific numbers any model produces.
"""
import ast
import pathlib

import pytest

from app.services.ppa_single_owner import compute_ppa_single_owner, solve_ppa_price_for_target_irr
from app.services.ppa_merchant import compute_merchant
from app.services.ppa_community_solar import compute_community_solar
from app.services.ppa_all_equity_flip import compute_ppa_all_equity_flip
from app.services.ppa_leveraged_flip import compute_ppa_leveraged_flip
from app.services.ppa_sale_leaseback import compute_sale_leaseback

APP_DIR = pathlib.Path(__file__).resolve().parent.parent / "app"
SOURCE_FILES = sorted(APP_DIR.rglob("*.py"))


# ----- Structural guards -----

def test_source_files_exist():
    assert len(SOURCE_FILES) >= 13


@pytest.mark.parametrize("path", SOURCE_FILES, ids=lambda p: p.name)
def test_module_parses(path):
    ast.parse(path.read_text())


@pytest.mark.parametrize("path", SOURCE_FILES, ids=lambda p: p.name)
def test_no_runaway_nesting(path):
    """No statement should sit deeper than 6 levels of indent.

    The broken tree reached 30 levels (120 columns). A cap well above normal
    style but far below the pathological case catches a re-introduced cascade.
    """
    tree = ast.parse(path.read_text())
    worst = max((n.col_offset for n in ast.walk(tree) if isinstance(n, ast.stmt)), default=0)
    assert worst // 4 <= 6, f"{path.name} nests {worst // 4} levels deep (col {worst})"


@pytest.mark.parametrize("path", SOURCE_FILES, ids=lambda p: p.name)
def test_public_functions_have_a_reachable_return(path):
    """Every public compute/helper function must return at a shallow depth.

    A value-returning `return` buried more than 3 levels inside a function is the
    signature of the original defect: reachable only if every enclosing branch
    happens to be true.
    """
    tree = ast.parse(path.read_text())
    for node in tree.body:
        if not isinstance(node, ast.FunctionDef) or node.name.startswith("_"):
            continue
        returns = [n for n in ast.walk(node) if isinstance(n, ast.Return) and n.value is not None]
        if not returns:
            continue
        shallowest = min((r.col_offset - node.col_offset) // 4 - 1 for r in returns)
        assert shallowest <= 3, (
            f"{path.name}::{node.name} has no return shallower than {shallowest} levels"
        )


def test_no_for_else_in_revenue_mode_dispatch():
    """`for/else` in the mode dispatch is always an indentation artifact.

    The re-indent turned `if len(...) == 8760: ... else: mode = 'simple'` into a
    `for ... else`, whose body runs on every completed loop -- silently forcing
    every request into simple mode.
    """
    for path in SOURCE_FILES:
        tree = ast.parse(path.read_text())
        for node in ast.walk(tree):
            if isinstance(node, (ast.For, ast.While)) and node.orelse:
                pytest.fail(f"{path.name}:{node.lineno} uses for/while-else")


# ----- Behavioural reachability -----

COMPUTES = [
    ("single_owner", compute_ppa_single_owner, "single_owner"),
    ("merchant", compute_merchant, "merchant"),
    ("community_solar", compute_community_solar, "community_solar"),
    ("all_equity_flip", compute_ppa_all_equity_flip, "all_equity_flip"),
    ("leveraged_flip", compute_ppa_leveraged_flip, "leveraged_flip"),
    ("sale_leaseback", compute_sale_leaseback, "sale_leaseback"),
]


@pytest.mark.parametrize("name,fn,fixture_name", COMPUTES, ids=[c[0] for c in COMPUTES])
def test_compute_returns_a_populated_dict(name, fn, fixture_name, request):
    """The headline regression: every model used to return None."""
    req = request.getfixturevalue(fixture_name)
    result = fn(req)
    assert isinstance(result, dict), f"{name} returned {type(result).__name__}"
    assert result, f"{name} returned an empty dict"
    # Every series must span year 0 through the analysis horizon.
    for key, value in result.items():
        if isinstance(value, list):
            assert len(value) == req.analysis_years + 1, f"{name}.{key} wrong length"

    # Series driven by the revenue loop must carry a non-zero entry -- all zeros
    # means the loop that fills them never ran. Two families are exempt because
    # zero is a legitimate answer: financing series in an unlevered scenario, and
    # optional revenue streams the scenario did not configure.
    OPTIONAL_KEYS = {
        "debt_service",
        "dscr",
        "interest",
        "taxes",
        "capacity_revenue",
        "ancillary_revenue",
    }
    for key, value in result.items():
        if isinstance(value, list) and key not in OPTIONAL_KEYS:
            assert any(v not in (0.0, None) for v in value), f"{name}.{key} is all zeros"


@pytest.mark.parametrize("mode", ["simple", "tou", "hourly"])
def test_every_revenue_mode_is_reachable(single_owner, mode):
    """simple/tou/hourly must each produce output.

    The originally reported symptom was that the single-owner revenue paths were
    nested inside the hourly loop, leaving simple mode unreachable.
    """
    req = single_owner.model_copy(update={"revenue_mode": mode})
    if mode == "tou":
        req = req.model_copy(update={"tou_prices_y1": [0.05, 0.09], "tou_shares": [0.6, 0.4]})
    if mode == "hourly":
        from tests.conftest import HOURLY_PRICES, HOURLY_ENERGY
        req = req.model_copy(
            update={"hourly_prices_y1": HOURLY_PRICES, "hourly_energy_kwh_y1": HOURLY_ENERGY}
        )
    result = compute_ppa_single_owner(req)
    assert result["irr"] is not None
    assert sum(result["energy_kwh"]) > 0
    assert sum(result["ppa_price"]) > 0


def test_revenue_modes_are_distinguishable(single_owner):
    """TOU with a different average price must not collapse onto simple mode.

    If the mode branches were mis-nested, every request would silently fall
    through to the same path and produce identical numbers.
    """
    simple = compute_ppa_single_owner(single_owner)
    tou = compute_ppa_single_owner(
        single_owner.model_copy(
            update={
                "revenue_mode": "tou",
                "tou_prices_y1": [0.05, 0.12],
                "tou_shares": [0.5, 0.5],
            }
        )
    )
    assert tou["irr"] != pytest.approx(simple["irr"])


def test_hourly_matches_simple_for_an_equivalent_flat_shape(single_owner):
    """A flat 8760 shape integrating to the same annual energy and price should
    reproduce simple mode, which pins the hourly accumulator's placement."""
    from tests.conftest import HOURLY_PRICES, HOURLY_ENERGY

    simple = compute_ppa_single_owner(single_owner.model_copy(update={"ppa_escalation": 0.0}))
    hourly = compute_ppa_single_owner(
        single_owner.model_copy(
            update={
                "revenue_mode": "hourly",
                "hourly_prices_y1": HOURLY_PRICES,
                "hourly_energy_kwh_y1": HOURLY_ENERGY,
                "hourly_escalation": 0.0,
                "ppa_escalation": 0.0,
            }
        )
    )
    assert hourly["energy_kwh"][1] == pytest.approx(simple["energy_kwh"][1], rel=1e-9)
    assert hourly["irr"] == pytest.approx(simple["irr"], rel=1e-6)


@pytest.mark.parametrize(
    "override",
    [
        {"revenue_mode": "tou", "tou_prices_y1": [0.05, 0.09], "tou_shares": [0.7, 0.4]},
        {"revenue_mode": "tou", "tou_prices_y1": [0.05], "tou_shares": [0.6, 0.4]},
        {"revenue_mode": "hourly", "hourly_prices_y1": [0.06] * 10, "hourly_energy_kwh_y1": [1.0] * 10},
        {"revenue_mode": "tou"},
        {"revenue_mode": "tou", "tou_prices_y1": [0.05, 0.09]},
        {"revenue_mode": "hourly"},
        {"revenue_mode": "hourly", "hourly_prices_y1": [0.06] * 8760},
    ],
    ids=[
        "tou_shares_dont_sum",
        "tou_length_mismatch",
        "hourly_wrong_length",
        "tou_no_arrays",
        "tou_missing_shares",
        "hourly_no_arrays",
        "hourly_missing_energy",
    ],
)
def test_invalid_mode_config_is_rejected(single_owner, override):
    """A revenue mode without usable data must raise, not silently model zero revenue.

    Silently falling back to simple mode was defensible for malformed arrays, but the
    same code path caught *missing* arrays too: mode stayed 'tou'/'hourly', no branch
    ran, and energy and revenue stayed zero for the whole horizon while the endpoint
    returned a confident NPV. Refusing to run is the only safe answer.
    """
    with pytest.raises(ValueError):
        compute_ppa_single_owner(single_owner.model_copy(update=override))


def test_unknown_revenue_mode_is_rejected(single_owner):
    with pytest.raises(ValueError, match="revenue_mode"):
        compute_ppa_single_owner(single_owner.model_copy(update={"revenue_mode": "banana"}))


def test_solve_ppa_path_is_reachable(single_owner_solve):
    """The solve path used to sit after an unconditional raise."""
    result = solve_ppa_price_for_target_irr(
        single_owner_solve,
        target_irr=single_owner_solve.target_irr,
        ppa_min=single_owner_solve.ppa_price_y1_min,
        ppa_max=single_owner_solve.ppa_price_y1_max,
    )
    assert isinstance(result, dict)
    assert "ppa_price_y1_solved" in result


def test_debt_sculpt_branch_is_reachable(single_owner):
    """Both debt branches must bind `interest` and `debt_payment`.

    Those two assignments used to live inside the `else`, so the sculpt branch
    left them undefined.
    """
    sculpt = compute_ppa_single_owner(single_owner.model_copy(update={"debt_sculpt": True}))
    level = compute_ppa_single_owner(single_owner.model_copy(update={"debt_sculpt": False}))
    assert sum(sculpt["interest"]) > 0
    assert sum(level["interest"]) > 0
    assert sculpt["irr"] != pytest.approx(level["irr"])
