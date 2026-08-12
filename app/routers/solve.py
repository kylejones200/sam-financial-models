"""Generic price solver: given a target return, what price clears it?

Previously only the single-owner model could answer this. Each model declares its
price lever and the return that lever moves, and the same bisection serves all of
them.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Any, Dict, Literal, Optional

from app.routers.btm import CommercialRequest, ThirdPartyRequest
from app.routers.ppa_all_equity_flip import AllEquityFlipRequest
from app.routers.ppa_community_solar import CommunitySolarRequest
from app.routers.ppa_leveraged_flip import LeveragedFlipRequest
from app.routers.ppa_merchant import MerchantRequest
from app.routers.ppa_sale_leaseback import SaleLeasebackRequest
from app.routers.ppa_single_owner import PPASingleOwnerRequest
from app.services.btm_commercial import compute_btm_commercial
from app.services.btm_third_party import compute_btm_third_party
from app.services.ppa_all_equity_flip import compute_ppa_all_equity_flip
from app.services.ppa_community_solar import compute_community_solar
from app.services.ppa_leveraged_flip import compute_ppa_leveraged_flip
from app.services.ppa_merchant import compute_merchant
from app.services.ppa_sale_leaseback import compute_sale_leaseback
from app.services.ppa_single_owner import compute_ppa_single_owner
from app.services.solver import solve_price_for_target

router = APIRouter()

ModelName = Literal[
    "single-owner",
    "merchant",
    "community-solar",
    "leveraged-flip",
    "all-equity-flip",
    "sale-leaseback",
    "commercial",
    "third-party",
]

# Each model's price lever, the return that lever moves, and the request type
# used to validate the inputs.
SOLVERS: Dict[str, Dict[str, Any]] = {
    "single-owner": {
        "request": PPASingleOwnerRequest,
        "compute": compute_ppa_single_owner,
        "price_field": "ppa_price_y1",
        "metric": "irr",
    },
    "merchant": {
        "request": MerchantRequest,
        "compute": compute_merchant,
        "price_field": "price_y1",
        "metric": "irr",
    },
    "community-solar": {
        "request": CommunitySolarRequest,
        "compute": compute_community_solar,
        "price_field": "subscriber_price_y1",
        "metric": "irr",
    },
    "leveraged-flip": {
        "request": LeveragedFlipRequest,
        "compute": compute_ppa_leveraged_flip,
        "price_field": "ppa_price_y1",
        "metric": "irr_sponsor",
    },
    "all-equity-flip": {
        "request": AllEquityFlipRequest,
        "compute": compute_ppa_all_equity_flip,
        "price_field": "ppa_price_y1",
        "metric": "irr_sponsor",
    },
    "sale-leaseback": {
        "request": SaleLeasebackRequest,
        "compute": compute_sale_leaseback,
        "price_field": "ppa_price_y1",
        "metric": "irr_lessor",
    },
    "commercial": {
        "request": CommercialRequest,
        "compute": compute_btm_commercial,
        "price_field": "retail_rate_y1",
        "metric": "irr",
    },
    "third-party": {
        "request": ThirdPartyRequest,
        "compute": compute_btm_third_party,
        "price_field": "ppa_price_y1",
        "metric": "irr_developer",
    },
}


class SolveRequest(BaseModel):
    model_name: ModelName = Field(
    ..., alias="model", description="Which model to solve"
    )
    target: float = Field(
    ..., ge=-0.99, description="Target return (fraction) for that model's headline IRR"
    )
    price_min: float = Field(1e-6, ge=0.0, description="Lower bound of the price search")
    price_max: float = Field(2.0, gt=0.0, description="Upper bound of the price search")
    inputs: Dict[str, Any] = Field(
    ..., description="A valid request body for the chosen model; its price field is overwritten"
    )

    model_config = {"populate_by_name": True, "protected_namespaces": ()}


class SolveResponse(BaseModel):
    model_name: str = Field(..., alias="model", description="The model that was solved")
    price_field: str = Field(..., description="The input field the solver varied")
    price_solved: float = Field(
    ..., description="Price the solver returned. Only a solution when converged is true."
    )
    metric: str = Field(..., description="The output the solver targeted")
    target: float = Field(..., description="The value the solver aimed for")
    achieved_metric: Optional[float] = Field(
    ..., description="What that output actually came to at price_solved"
    )
    converged: bool = Field(
    ..., description="False when the target is unreachable within the search bounds"
    )
    solve_message: str = Field(
    ..., description="Why the search ended: converged, out of range, or a step discontinuity"
    )
    result: Dict[str, Any] = Field(..., description="Full model output at price_solved")

    model_config = {"populate_by_name": True, "protected_namespaces": ()}


@router.post("/solve", response_model=SolveResponse)
def solve(req: SolveRequest):
    """Solve any model for the price that hits a target return.

    The inputs are validated against the chosen model's own request schema, so a
    bad body fails the same way it would on that model's compute endpoint.
    """
    spec = SOLVERS[req.model_name]

    try:
        validated = spec["request"](**{**req.inputs, spec["price_field"]: req.price_min})
    except Exception as exc:
        raise HTTPException(422, detail=f"inputs are not valid for {req.model_name}: {exc}")

    outcome = solve_price_for_target(
        validated,
        compute=spec["compute"],
        price_field=spec["price_field"],
        metric=spec["metric"],
        target=req.target,
        price_min=req.price_min,
        price_max=req.price_max,
    )

    return SolveResponse(
        model=req.model_name,
        price_field=spec["price_field"],
        price_solved=outcome.pop("price_solved"),
        metric=spec["metric"],
        target=req.target,
        achieved_metric=outcome.pop("achieved_metric"),
        converged=outcome.pop("converged"),
        solve_message=outcome.pop("solve_message"),
        result=outcome,
    )
