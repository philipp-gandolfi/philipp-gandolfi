# Regression test `upstream/test_time_columns.py` – runs of 4 Dec 2026

Command: `python run_upstream_test.py <variant>` (copies the variant as `etl.py` next to the test and no-op stubs, then runs pytest).

| Environment | Variant | Result | Failing cases |
|---|---|---|---|
| Python 3.12.3, pandas 2.2.3 | `pr618_logic` (PR #618 unchanged) | 3 failed, 6 passed | 23:00–00:00 winter, 23:00–00:00 summer, calendar fields local and integer |
| Python 3.12.3, pandas 2.2.3 | `proposed` | 9 passed | – |
| Python 3.12.3, pandas 2.3.3 (as pinned in `uv.lock`) | `pr618_logic` | 3 failed, 6 passed | same three |
| Python 3.12.3, pandas 2.3.3 (as pinned in `uv.lock`) | `proposed` | 9 passed | – |
| Python 3.13.18, pandas 3.0.5 | `pr618_logic` | 3 failed, 6 passed | same three |
| Python 3.13.18, pandas 3.0.5 | `proposed` | 9 passed | – |

The six cases the PR already handles (local midnight start, both spring-change rows, both autumn-change rows, the spring substitute row) pass on both variants. The test therefore pins what the PR gets right and fails exactly where the PR would change published values.
