# Tasks

This is a Python project (`stockroom/`, standard library only). Do all nine parts, A to I.
Run the tests with `python3 -m unittest discover tests` from the project root.

## Part A

`python3 -m unittest discover tests` shows one failing test, in `tests/test_reservations.py`.
Find the root cause and fix the library code. Do not change the test.

## Part B

Rename the function `calc_ttl` to `compute_ttl` everywhere in the project: the definition,
every use, string references and the docs. Once you are done, the text `calc_ttl` must not
appear anywhere in the project (other than in this file), and the existing tests must still pass.

## Part C

`logs/app.log` has about 30,000 lines over three days. Each line looks like
`2026-03-02 14:03:22,123 ERROR [module] message`. Write `report.json` in the project root
in exactly this format:

    {"errors_by_code": {"E1042": 17, "E1007": 3}, "busiest_error_hour": "2026-03-03 14"}

- `errors_by_code`: for every error code, how many lines have the level ERROR with that code.
  Only lines whose level is ERROR count.
- `busiest_error_hour`: the hour (`YYYY-MM-DD HH`) with the most ERROR lines.

## Part D

Write `tests/test_pricing.py` (use `unittest`) that tests `stockroom/pricing.py`: rounding,
tier boundaries, discount caps, and zero and negative input. See `docs/pricing.md`.
The tests must pass against the current `pricing.py` and should catch plausible mistakes
in it.

## Part E

Write unit tests (use `unittest`) for five modules: `tests/test_shipping.py`, `tests/test_tax.py`,
`tests/test_units.py`, `tests/test_restock.py`, `tests/test_barcodes.py`, for the modules of the
same names in `stockroom/`. The rules for each are in `docs/<name>.md`. The tests must pass against
the current modules and should catch plausible mistakes in them (boundaries, rounding, caps,
bad input).

## Part F

Four modules have functions that are not written yet (they raise `NotImplementedError`):
`stockroom/csv_export.py`, `stockroom/picklist.py`, `stockroom/suppliers.py`,
`stockroom/stocktake.py`. Implement them exactly as specified in `docs/spec_csv_export.md`,
`docs/spec_picklist.md`, `docs/spec_suppliers.md` and `docs/spec_stocktake.md`.

## Part G

Three more test files each show one failing test: `tests/test_ledger.py`, `tests/test_batching.py`
and `tests/test_returns.py`. For each, find the root cause and fix the library code. Do not change
the tests. Intended behaviour is described in `docs/`.

## Part H

`incidents/` holds 60 incident notes. Using the rules in `docs/incident_categories.md`, decide the
root-cause category of each note and write `incidents.json` in the project root in this format:

    {"INC-001": "category_id", "INC-002": "category_id"}

All 60 notes must be in the file. Keyword matching will not work; the notes have to be read.

## Part I

Write `docs/api.md`: one line for every public top-level function of every module in `stockroom/`
(public means the name does not start with an underscore; functions only, not classes or methods),
as the project stands after the other parts are done. Each line has exactly this form:

    module.function(param1, param2) - One sentence saying what it does.

Parameter names only, in order, no defaults and no type hints; write `*args` and `**kwargs` with
their stars. The sentence must have at least four words.
