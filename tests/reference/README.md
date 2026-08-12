# SAM reference fixtures

The test suite proves the models are **self-consistent**. It cannot prove they are
**correct** — only a comparison against a real NREL SAM run can do that.

This directory holds those comparisons. It is empty of real fixtures until someone
produces them from SAM, and `tests/test_sam_reference.py` skips loudly while it is.

**No expected value in here may be computed by this codebase.** A fixture built
from our own output would test nothing and would quietly bless whatever we got
wrong.

## Producing a fixture

1. Open NREL SAM and build a case matching one of our models — start with
   PPA Single Owner, which is closest to `/ppa/single-owner/compute`.
2. Enter inputs that map cleanly onto our request fields. Avoid SAM features we do
   not implement (capacity payments, curtailment, sub-annual resolution); see
   `docs/modeling-assumptions.md`.
3. Record SAM's reported metrics and, if you can, its annual cash flow table.
4. Copy `sam_single_owner.example.json` to a name **without** `.example`, fill in
   the inputs and the values SAM reported, and note the SAM version.

## Fixture format

```json
{
  "description": "what this case is, and anything unusual about it",
  "sam_version": "2024.12.12",
  "endpoint": "single-owner",
  "inputs": { "...": "a valid request body for that endpoint" },
  "expected": {
    "irr": {"value": 0.1234, "tolerance": 0.001},
    "lcoe": {"value": 0.0456, "tolerance": 0.0005}
  }
}
```

`tolerance` is absolute and required — you are stating how close is close enough,
which is a modelling judgement, not something the test should guess.

## Expect differences

Some are conventions, not errors, and belong in `description` rather than a wider
tolerance:

- Our LCOE is unlevered; check which basis the SAM figure uses.
- Our depreciation is truncated at `analysis_years`.
- Our IDC assumes a linear monthly draw.
- We take no negative taxes; SAM's treatment of loss years may differ.

If a difference cannot be explained by a documented convention, it is a bug in
this codebase — file it rather than widening the tolerance.
