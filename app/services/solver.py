"""Solve any model for the price that hits a target return.

The single-owner model had a bespoke bisection bolted onto it. Every other model
has the same question -- what price clears my hurdle? -- and the same answer
shape, so the search lives here once and each model declares which field is its
price lever and which output is its return.

The two properties that matter are inherited by all of them:

* **A failed search says so.** IRR need not be monotonic in price, and a target
  can simply be out of reach. The result always carries `converged`, and callers
  that ignore it get a price that is honestly labelled as the closest sampled.
* **Each model evaluation is cached**, since a single bisection step is a full
  25-year cash flow build.
"""
from __future__ import annotations

import math
from types import SimpleNamespace
from typing import Any, Callable, Dict


def solve_price_for_target(
    base_req: Any,
    compute: Callable[[Any], Dict],
    price_field: str,
    metric: str,
    target: float,
    price_min: float = 1e-6,
    price_max: float = 2.0,
    max_iter: int = 80,
    tolerance: float = 1e-6,
) -> Dict:
    """Bisect `price_field` until `metric` reaches `target`.

    `metric` names a scalar in the compute result -- `irr` for a single-owner
    project, `irr_developer` for third-party ownership, and so on.
    """
    data = base_req.model_dump() if hasattr(base_req, "model_dump") else dict(base_req)
    cache: Dict[float, float] = {}

    def evaluate(price: float) -> float:
        """The target metric at a price; an undefined return is treated as -1.0."""
        if price not in cache:
            result = compute(SimpleNamespace(**{**data, price_field: price}))
            value = result.get(metric)
            cache[price] = value if value is not None else -1.0
        return cache[price]

    def build_result(price: float, converged: bool, message: str) -> Dict:
        result = compute(SimpleNamespace(**{**data, price_field: price}))
        result["price_solved"] = price
        result["achieved_metric"] = result.get(metric)
        result["converged"] = converged
        result["solve_message"] = message
        return result

    # Log-spaced sampling catches crossings at both ends, since the metric is not
    # guaranteed monotonic in price once tax and leverage are involved.
    low = max(price_min, 1e-9)
    high = max(price_max, low * 1.01)
    candidates = [
        math.exp(math.log(low) + (math.log(high + 1e-12) - math.log(low)) * i / 10)
        for i in range(11)
    ]

    lo = hi = None
    for a, b in zip(candidates, candidates[1:]):
        if (evaluate(a) - target) * (evaluate(b) - target) <= 0:
            lo, hi = a, b
            break

    if lo is None:
        closest = min(candidates, key=lambda p: abs(evaluate(p) - target))
        return build_result(
            closest,
            False,
            f"target {metric}={target:.4g} is not attainable for any {price_field} in "
            f"[{price_min:.6g}, {price_max:.6g}]; returning the closest price sampled "
            f"({metric} {evaluate(closest):.4g}).",
        )

    f_lo = evaluate(lo) - target
    for _ in range(max_iter):
        mid = (lo + hi) / 2.0
        f_mid = evaluate(mid) - target
        if abs(f_mid) < tolerance:
            return build_result(mid, True, "converged")
        if f_lo * f_mid <= 0:
            hi = mid
        else:
            lo, f_lo = mid, f_mid

    mid = (lo + hi) / 2.0
    achieved = evaluate(mid)
    converged = abs(achieved - target) < tolerance

    if not converged and (hi - lo) < 1e-9 * max(1.0, hi):
        # The bracket collapsed to a point while the metric still misses the target,
        # so the metric steps across that price rather than passing through it. The
        # partnership flips are the usual cause: flip_year is an integer, so the
        # sponsor's return jumps as the price crosses the threshold that buys tax
        # equity its return a year earlier. No price yields the target exactly.
        return build_result(
            mid,
            False,
            f"{metric} is discontinuous at {price_field}={mid:.6g}: it steps from one "
            f"side of the target to the other without passing through it (nearest "
            f"value {achieved:.6g}). This is expected where an integer-valued input "
            f"such as flip_year moves with price.",
        )

    return build_result(
        mid,
        converged,
        f"bisection stopped after {max_iter} iterations at {metric} {achieved:.6g}.",
    )
