"""Request validation shared by every model endpoint.

These checks used to be absent, so a request naming a revenue mode it supplied no
data for, or an unsupported MACRS class, produced a 200 response built on zero
revenue or zero depreciation. They are now 422s.
"""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, model_validator

from app.services.common import resolve_revenue_mode
from app.services.finance_core import MACRS_CLASSES

RevenueMode = Literal["simple", "tou", "hourly"]
MacrsClass = Literal[3, 5, 7, 10, 15, 20]


class RevenueModeValidatorMixin(BaseModel):
    """Rejects a revenue_mode whose supporting arrays are missing or malformed."""

    @model_validator(mode="after")
    def _validate_revenue_mode(self):
        try:
            resolve_revenue_mode(self)
        except ValueError as exc:
            raise ValueError(str(exc)) from exc
        return self


class IncentiveValidatorMixin(BaseModel):
    """ITC and PTC are mutually exclusive for the same facility under US tax law."""

    @model_validator(mode="after")
    def _validate_incentives(self):
        itc = getattr(self, "itc_fraction", 0.0) or 0.0
        ptc = getattr(self, "ptc_per_kwh", 0.0) or 0.0
        ptc_years = getattr(self, "ptc_years", 0) or 0
        if itc > 0 and ptc > 0 and ptc_years > 0:
            raise ValueError(
                "itc_fraction and ptc_per_kwh cannot both be claimed for the same "
                "facility; set one of them to 0"
            )
        return self


class DebtValidatorMixin(BaseModel):
    """Debt sizing needs a term, whichever sizing basis is chosen."""

    @model_validator(mode="after")
    def _validate_debt(self):
        term = getattr(self, "debt_term", 0) or 0
        if getattr(self, "size_debt_to_dscr", False) and term <= 0:
            raise ValueError("size_debt_to_dscr requires debt_term > 0")
        if getattr(self, "debt_sculpt", False) and term <= 0:
            raise ValueError("debt_sculpt requires debt_term > 0")
        if (getattr(self, "debt_fraction", 0.0) or 0.0) > 0 and term <= 0 and not getattr(
            self, "size_debt_to_dscr", False
        ):
            raise ValueError("debt_fraction > 0 requires debt_term > 0")
        return self


__all__ = [
    "MACRS_CLASSES",
    "MacrsClass",
    "RevenueMode",
    "RevenueModeValidatorMixin",
    "IncentiveValidatorMixin",
    "DebtValidatorMixin",
]
