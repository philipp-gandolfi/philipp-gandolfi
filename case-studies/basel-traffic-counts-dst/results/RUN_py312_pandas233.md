# DST check for data-processing PR #618

Python 3.12.3, pandas 2.3.3, fixture: 96 synthetic rows

| Check | main_2e6b0a9 | pr618_on_main | proposed | alt_plus1h |
|---|---|---|---|---|
| K1 Calendar fields (Year … DayOfYear) in local time | ok | **96 finding(s)** | ok | ok |
| K2 UTC start correct (spring row excluded) | **1 finding(s)** | ok | ok | ok |
| K3 UTC end correct | **1 finding(s)** | **4 finding(s)** | ok | **2 finding(s)** |
| K4 60 min per row, 120 min for the summed autumn row | **2 finding(s)** | **4 finding(s)** | ok | **1 finding(s)** |
| K5 Calendar values are integers (CSV and SQLite) | ok | **97 finding(s)** | ok | ok |
| K6 Each row exactly once, in the file of its local year | ok | **96 finding(s)** | ok | ok |
| K7 UTC start unique per counting site | **1 finding(s)** | ok | ok | ok |
| K8 Spring row 02:00 kept, without an invented UTC start | **1 finding(s)** | ok | ok | ok |

## Findings per variant (at most three examples per check)

### main_2e6b0a9
- K2: 25.10.2026 02:00–03:00: start 2026-10-25 01:00Z instead of 2026-10-25 00:00Z
- K3: 25.10.2026 01:00–02:00: end 2026-10-25 01:00Z instead of 2026-10-25 00:00Z
- K4: 25.10.2026 01:00–02:00: +120 min instead of +60 min; 25.10.2026 02:00–03:00: +60 min instead of +120 min
- K7: 29.03.2026 03:00–04:00 and 29.03.2026 02:00–03:00: both 2026-03-29 01:00Z
- K8: 29.03.2026 02:00–03:00: start 2026-03-29 01:00Z, ValuesEdited=1
- compared with the documented pattern: as expected

### pr618_on_main
- K1: 31.12.2025 00:00–01:00: Day 30 instead of 31, Weekday 1 instead of 2, HourFrom 23 instead of 0, DayOfYear 364 instead of 365; 31.12.2025 01:00–02:00: HourFrom 0 instead of 1; 31.12.2025 02:00–03:00: HourFrom 1 instead of 2 (+93 more)
- K3: 31.12.2025 23:00–00:00: end 2025-12-30 23:00Z instead of 2025-12-31 23:00Z; 01.01.2026 23:00–00:00: end 2025-12-31 23:00Z instead of 2026-01-01 23:00Z; 29.03.2026 23:00–00:00: end 2026-03-28 23:00Z instead of 2026-03-29 22:00Z (+1 more)
- K4: 31.12.2025 23:00–00:00: -1380 min instead of +60 min; 01.01.2026 23:00–00:00: -1380 min instead of +60 min; 29.03.2026 23:00–00:00: -1320 min instead of +60 min (+1 more)
- K5: 31.12.2025 00:00–01:00: Year='2025.0', Month='12.0', Day='30.0', Weekday='1.0', HourFrom='23.0', DayOfYear='364.0'; 31.12.2025 01:00–02:00: Year='2025.0', Month='12.0', Day='31.0', Weekday='2.0', HourFrom='0.0', DayOfYear='365.0'; 31.12.2025 02:00–03:00: Year='2025.0', Month='12.0', Day='31.0', Weekday='2.0', HourFrom='1.0', DayOfYear='365.0' (+94 more)
- K6: 31.12.2025 00:00–01:00: in year file ['2025.0'] (expected 2025); 31.12.2025 01:00–02:00: in year file ['2025.0'] (expected 2025); 31.12.2025 02:00–03:00: in year file ['2025.0'] (expected 2025) (+93 more)
- compared with the documented pattern: as expected

### proposed
- no findings
- compared with the documented pattern: as expected

### alt_plus1h
- K3: 29.03.2026 02:00–03:00: end empty instead of 2026-03-29 01:00Z; 25.10.2026 02:00–03:00: end 2026-10-25 01:00Z instead of 2026-10-25 02:00Z
- K4: 25.10.2026 02:00–03:00: +60 min instead of +120 min
- compared with the documented pattern: as expected

## Cross-check against the live API (counting site 815)

Model 'current code + portal reads local time' reproduces 17 of 17 observed intervals.

Overall: as documented
