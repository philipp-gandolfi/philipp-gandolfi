# Basel traffic counts: a daylight-saving review before merge

`review` · public data quality · Open Data Basel-Stadt · review posted 4 December 2026, awaiting response

Open Data Basel-Stadt publishes hourly bicycle and pedestrian counts as dataset [100013](https://data.bs.ch/explore/dataset/100013/). An outside contributor opened [PR #618](https://github.com/opendatabs/data-processing/pull/618) to make the job's timestamps time-zone aware, and the team [agreed to adopt a modified version](https://github.com/opendatabs/data-processing/pull/618#issuecomment-6290139045). Before that happens, I ran the job's own processing step against the PR and wrote down what it fixes, what it would also change, and a small fix with a regression test.

## Problem

The counting stations deliver local clock time. Twice a year that clock is ambiguous: in spring the hour 02:00–03:00 does not exist, in autumn it happens twice. The [dataset description](https://data.bs.ch/explore/dataset/100013/information/) says the spring day has 23 hours and that the two autumn hours are summed into one row. Today the job writes naive local timestamps and the portal converts them, so the autumn intervals come out wrong. PR #618 converts to UTC inside the job instead.

## Input

| Input | Source | Kind |
|---|---|---|
| `etl.py` on `main` (2e6b0a9, 3 Dec 2026) and on PR #618 (3ec51a3) | [opendatabs/data-processing](https://github.com/opendatabs/data-processing), MIT | real code, unchanged copies in `variants/` |
| 96 source rows for 31.12.2025, 01.01.2026, 29.03.2026 and 25.10.2026 | `fixtures/Velo_Fuss_Count.csv` | synthetic counts, real time structure |
| 17 published intervals of counting site 815 | [public API](https://data.bs.ch/api/explore/v2.1/catalog/datasets/100013/records), read on 4 Dec 2026, in `evidence/` | live observation |

The live check showed two details the fixture copies: the last hour of each day ends with `TimeTo = "00:00"`, and the spring changeover day has 24 rows, not 23: the row 02:00–03:00 exists and is flagged as a substitute value (`ValuesEdited = 1`).

## Method

1. Run the real `parse_truncate()` of four variants offline: today's code, the PR, the proposed fix and the obvious alternative (`DateTimeTo = DateTimeFrom + 1 h`). FTP, dashboard and change tracking are replaced by no-op stubs.
2. Check what the job would publish (converted CSV, one CSV per year, SQLite) against expectations computed independently with Python's `zoneinfo`, not with pandas.
3. Cross-check the model of today's publication against the live API: it reproduces 17 of 17 observed intervals.
4. Run a nine-case regression test against the unchanged PR logic and against the fix, under pandas 2.2.3, 2.3.3 (the version the job pins) and 3.0.5.

## Result

| Check | today | PR #618 | proposed fix | alternative +1 h |
|---|---|---|---|---|
| K1 calendar fields (Year … DayOfYear) in local time | ok | 96 rows differ | ok | ok |
| K2 UTC start correct | 1 finding | ok | ok | ok |
| K3 UTC end correct | 1 finding | 4 findings | ok | 2 findings |
| K4 60 min per row, 120 min for the summed autumn row | 2 findings | 4 findings | ok | 1 finding |
| K5 calendar values are integers in CSV and SQLite | ok | 97 findings | ok | ok |
| K6 each row once, in the file of its local year | ok | 96 findings | ok | ok |
| K7 UTC start unique per site | 1 finding | ok | ok | ok |
| K8 spring row kept without an invented start | 1 finding | ok | ok | ok |

What the PR fixes: the autumn changeover. The summed row 02:00–03:00 runs from 00:00 to 02:00 UTC, as the dataset description implies; today it is published as one hour and the hour before it as two.

What the PR would also change, as written:

1. **Negative intervals.** For every 23:00–00:00 row, `DateTimeTo` is built from the same date and lands 22 to 23 hours before `DateTimeFrom`.
2. **Shifted calendar fields.** `Year` … `DayOfYear` are derived from UTC, so `HourFrom` moves by one or two hours on every row, and the first hour of the year falls into the previous year.
3. **Renamed yearly files.** The spring substitute row gets no start time, which turns the calendar columns into floats: `2026.0` in the files and `2026.0_Velo_Fuss_Count.csv` instead of the documented `2026_Velo_Fuss_Count.csv`.

The proposed fix keeps the PR's UTC conversion, derives the calendar fields from local time and moves `TimeTo = "00:00"` to the next day: one function with 13 statements (`patch/`). The alternative `+1 h` fails the summed autumn row.

## My contribution

- Reproduced the behaviour with the job's real code, the pinned pandas version and live API values.
- Wrote the check (`dst_check.py`), the fixture, the fix (`patch/`) and the regression test (`upstream/test_time_columns.py`).
- Posted [a review on PR #618](https://github.com/opendatabs/data-processing/pull/618#issuecomment-7404880195) on 4 December 2026 with a minimal reproduction, the fix, the regression test and one open question for the data owner.

The pipeline, the dataset and PR #618 are the work of Open Data Basel-Stadt and the PR's author. I built this review with AI assistance (Claude) and checked every number by running the code.

## Open points

- **Awaiting the team's response** on the review and on whether the fix or the test goes into their version.
- **Awaiting a decision by the data owner:** should the spring substitute value be published and counted in daily totals? The dataset description says that day has 23 hours; the API delivers 24 rows.
- Tested path: the `Velo_Fuss_Count.csv` branch. The other source files use the same conversion lines but were not run. The live cross-check covers one counting site.
- Side finding, not part of the review: under pandas 3 today's job stops at `TrafficType.replace` on a categorical column. The job pins pandas 2.3.3, so nothing breaks now.

## Reproduce

```bash
python -m venv .venv && . .venv/bin/activate
pip install "pandas==2.3.3" pytest
python make_fixture.py              # writes fixtures/Velo_Fuss_Count.csv
python dst_check.py                 # matrix above; exit code 0 = pattern as documented
python run_upstream_test.py proposed      # 9 passed
python run_upstream_test.py pr618_logic   # 3 failed, 6 passed
```

No network access is needed. `make_variants.py` rebuilds the two derived variants from the PR copy. Recorded runs are in `results/`.

## Files

| Path | Content |
|---|---|
| `dst_check.py` | differential check, eight rules, live cross-check |
| `fixtures/`, `make_fixture.py` | synthetic source file and its generator |
| `evidence/live_api_observations.json` | 17 intervals read from the public API |
| `variants/` | `etl.py` copies (MIT, Open Data Basel-Stadt) and the two derived variants |
| `patch/` | the fix as a diff against `main` and against the PR |
| `upstream/` | regression test draft and the unchanged PR logic as a function |
| `results/` | recorded runs |

Licence: MIT for the files written for this review; the copies in `variants/` keep their MIT notice, see `NOTICE`.
