# SWYNEX Task 2: Generate simulated readings

Simulated energy monitoring project. All data is synthetic.

## Workflow
`input/practice-data.csv` (baseline) → `simulator.py` → flag check → `output/simulated-readings.csv`

The baseline supplies sensor names, status values, value ranges and the last timestamp. The original file is not modified.

## Run it (Python 3.8+, no extra packages)
    python simulator.py
    python run_tests.py

Options: `--count 160 --missing-rate 0.05 --seed 42`. The same seed gives the same output.

## Output columns
| Column | Meaning |
|---|---|
| timestamp | UTC, one reading per hour after the last baseline reading |
| sensor_id | Synthetic identifier |
| watts | Power in watts |
| voltage | Treated as volts |
| status | open / pending / closed |
| quality_flag | OK, MISSING:field, OUT_OF_RANGE:field or NOT_A_NUMBER:field |

## Assumptions and decisions
- Valid ranges are my assumptions: watts 0 to 500, voltage 0 to 12.
- Missing values are injected on purpose (about 5%), left blank and flagged, never filled in.
- Task 1 logic was not imported; the baseline is read from the supplied input, so this folder runs on its own.

## Validation
Four cases: normal, missing value, limit violation, empty input. See `output/validation-results.csv` and `output/test-log.txt`.

## Limitations
- Values are uniformly random, so they do not show real daily usage patterns or relations between fields.
- At most one value is dropped per row.
- Flags check blanks and the numeric ranges only, not timestamp format or status names.
- No physical sensor or live streaming.
- `mock-input.json` is kept for reference and is not read.
