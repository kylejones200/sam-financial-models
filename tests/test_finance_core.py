"""Core financial math: checked against closed-form identities, not golden values."""
import pytest

from app.services.finance_core import (
    MACRS_CLASSES,
    crf,
    npv,
    irr,
    lcoe_pv,
    macrs_schedule,
    amortization_schedule,
    debt_sculpt_schedule,
    compute_idc,
)


def test_crf_zero_rate():
    assert abs(crf(0.0, 10) - 0.1) < 1e-9


def test_crf_positive():
    val = crf(0.08, 20)
    assert 0.1 < val < 0.12


def test_npv_irr_consistency():
    cfs = [-1000, 300, 300, 300, 300, 300]
    i = irr(cfs)
    assert i is not None
    assert abs(npv(i, cfs)) < 1e-6


def test_irr_returns_none_when_no_sign_change():
    # numpy_financial yields nan here; the wrapper must normalize it to None so
    # the value stays JSON-serializable.
    assert irr([100.0, 200.0, 300.0]) is None
    assert irr([-100.0, -200.0]) is None


# ----- MACRS -----

@pytest.mark.parametrize("class_years,expected_len", [(5, 6), (7, 8), (15, 16)])
def test_macrs_recovers_full_basis(class_years, expected_len):
    """Every MACRS table must depreciate 100% of basis over its full recovery period.

    Regression guard: the schedule used to return after year 1 only, and the
    15-year table summed to 0.9996 instead of 1.0.
    """
    sched = macrs_schedule(class_years, 30, 1_000_000.0)
    assert sum(sched) == pytest.approx(1_000_000.0, abs=1e-6)
    assert sum(1 for v in sched if v > 0) == expected_len
    assert sched[0] == 0.0  # year 0 carries no depreciation


def test_macrs_truncates_at_analysis_horizon():
    # 5-year MACRS, 3-year horizon: 20% + 32% + 19.2% = 71.2% of basis
    assert sum(macrs_schedule(5, 3, 1_000_000.0)) == pytest.approx(712_000.0)


def test_macrs_rejects_an_unsupported_class():
    """Returning zeros silently stripped every dollar of depreciation from the model."""
    with pytest.raises(ValueError, match="macrs_class_years"):
        macrs_schedule(9, 10, 1_000_000.0)


@pytest.mark.parametrize("class_years", MACRS_CLASSES)
def test_every_macrs_table_recovers_the_full_basis(class_years):
    sched = macrs_schedule(class_years, 30, 1_000_000.0)
    assert sum(sched) == pytest.approx(1_000_000.0, rel=1e-9)


# ----- Amortization -----

def test_amortization_repays_exactly_and_prices_to_par():
    principal, rate, term, horizon = 500_000.0, 0.05, 18, 25
    s = amortization_schedule(principal, rate, term, horizon)
    assert sum(s["principal"]) == pytest.approx(principal, abs=1e-6)
    # A fixed-rate loan's payments discounted at its own rate equal the principal.
    pv = sum(s["payment"][y] / (1 + rate) ** y for y in range(1, horizon + 1))
    assert pv == pytest.approx(principal, rel=1e-9)


def test_amortization_is_level_within_term_and_zero_after():
    s = amortization_schedule(500_000.0, 0.05, 18, 25)
    in_term = s["payment"][1:19]
    assert max(in_term) == pytest.approx(min(in_term), rel=1e-9)
    assert all(v == 0.0 for v in s["payment"][19:])
    # Regression guard: payments used to be zeroed for every year.
    assert in_term[0] > 0.0


def test_amortization_interest_declines():
    s = amortization_schedule(500_000.0, 0.05, 18, 25)
    interest = s["interest"][1:19]
    assert all(a > b for a, b in zip(interest, interest[1:]))


def test_amortization_degenerate_inputs():
    for args in [(0.0, 0.05, 18, 25), (500_000.0, 0.05, 0, 25)]:
        s = amortization_schedule(*args)
        assert all(v == 0.0 for v in s["payment"])


# ----- DSCR sculpting -----

def test_sculpt_repays_exactly_and_prices_to_par():
    principal, rate, term, horizon = 500_000.0, 0.05, 18, 25
    cfads = [0.0] + [80_000.0] * horizon
    s = debt_sculpt_schedule(principal, rate, term, horizon, cfads, 1.3)
    assert sum(s["principal"]) == pytest.approx(principal, abs=1e-6)
    pv = sum(s["payment"][y] / (1 + rate) ** y for y in range(1, horizon + 1))
    assert pv == pytest.approx(principal, rel=1e-9)


def test_sculpt_produces_flat_dscr_on_flat_cfads():
    """Sculpting scales debt service to the CFADS shape, so DSCR is constant.

    It equals target_dscr only when the debt is sized to it -- see the docstring
    on debt_sculpt_schedule.
    """
    horizon, term = 25, 18
    cfads = [0.0] + [80_000.0] * horizon
    s = debt_sculpt_schedule(500_000.0, 0.05, term, horizon, cfads, 1.3)
    dscr = [cfads[y] / s["payment"][y] for y in range(1, term + 1)]
    assert max(dscr) == pytest.approx(min(dscr), rel=1e-9)


def test_sculpt_tracks_a_ramping_cfads_profile():
    horizon, term = 20, 15
    cfads = [0.0] + [50_000.0 + 2_000.0 * y for y in range(1, horizon + 1)]
    s = debt_sculpt_schedule(400_000.0, 0.06, term, horizon, cfads, 1.4)
    payments = s["payment"][1 : term + 1]
    # Debt service should rise with CFADS rather than stay level.
    assert all(a < b for a, b in zip(payments, payments[1:]))
    assert sum(s["principal"]) == pytest.approx(400_000.0, abs=1e-6)


def test_sculpt_falls_back_to_amortization_on_nonpositive_cfads():
    horizon, term = 25, 18
    cfads = [0.0] * (horizon + 1)
    sculpt = debt_sculpt_schedule(500_000.0, 0.05, term, horizon, cfads, 1.3)
    level = amortization_schedule(500_000.0, 0.05, term, horizon)
    assert sculpt["payment"] == pytest.approx(level["payment"])


# ----- IDC -----

def test_idc_linear_draw_closed_form():
    # Linear monthly draws: interest = D*r_m * (1+2+...+m) where D = capex/m.
    capex, months, rate = 1_000_000.0, 12, 0.06
    expected = (capex / months) * (rate / 12) * (months * (months + 1) / 2)
    assert compute_idc(capex, months, rate) == pytest.approx(expected)


@pytest.mark.parametrize("args", [(1_000_000.0, 0, 0.06), (1_000_000.0, 12, 0.0), (0.0, 12, 0.06)])
def test_idc_zero_cases(args):
    assert compute_idc(*args) == 0.0


# ----- LCOE -----

def test_lcoe_is_pv_ratio():
    costs = [1_000.0, 100.0, 100.0]
    energy = [0.0, 1_000.0, 1_000.0]
    r = 0.10
    pv_c = 1_000.0 + 100.0 / 1.1 + 100.0 / 1.21
    pv_e = 1_000.0 / 1.1 + 1_000.0 / 1.21
    assert lcoe_pv(costs, energy, r) == pytest.approx(pv_c / pv_e)


def test_lcoe_infinite_without_energy():
    assert lcoe_pv([100.0], [0.0], 0.07) == float("inf")
