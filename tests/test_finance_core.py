from app.services.finance_core import crf, npv, irr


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
