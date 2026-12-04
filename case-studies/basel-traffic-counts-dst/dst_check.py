#!/usr/bin/env python3
"""Differential DST check for Open Data Basel-Stadt, data-processing PR #618.

1. Copies each etl.py variant into its own temporary folder next to no-op stubs for
   `common`, `dashboard_calc` and `dotenv` (no FTP, no network, no dashboard files).
2. Runs the real `parse_truncate("data_orig", "Velo_Fuss_Count.csv")` on the synthetic fixture.
3. Reads what the job would publish (converted CSV, one CSV per year, SQLite table) and checks
   it against expectations computed independently with Python's zoneinfo.
4. Cross-checks the model of today's publication (naive local time read by the data portal)
   against values observed in the live API (evidence/live_api_observations.json).

Usage:
    python dst_check.py [--variants DIR] [--fixture FILE] [--json OUT]

Exit code 0: every variant shows exactly the pass/fail pattern in EXPECTED and the portal
model reproduces every live observation. The script makes no network calls.
"""

import argparse
import csv
import json
import platform
import re
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

HERE = Path(__file__).resolve().parent
ZURICH = ZoneInfo("Europe/Zurich")
UTC = timezone.utc
SOURCE_FILE = "Velo_Fuss_Count.csv"
CALENDAR = ["Year", "Month", "Day", "Weekday", "HourFrom", "DayOfYear"]

STUBS = {
    "common/__init__.py": "def upload_ftp(*args, **kwargs):\n    pass\n\n\ndef create_indices(*args, **kwargs):\n    pass\n",
    "common/change_tracking.py": "def has_changed(path):\n    return True\n\n\ndef update_hash_file(path):\n    pass\n",
    "dotenv.py": "def load_dotenv(*args, **kwargs):\n    return False\n",
    "dashboard_calc.py": (
        "def create_files_for_dashboard(df, filename):\n    pass\n\n\n"
        "def download_weather_station_data():\n    pass\n\n\n"
        "def upload_list_of_lists():\n    pass\n"
    ),
}

RUNNER = (
    "import sys\n"
    "sys.path.insert(0, sys.argv[1])\n"
    "import etl\n"
    "etl.create_databases()\n"
    "print(etl.parse_truncate('data_orig', 'Velo_Fuss_Count.csv'))\n"
)

CHECKS = {
    "K1": "Calendar fields (Year … DayOfYear) in local time",
    "K2": "UTC start correct (spring row excluded)",
    "K3": "UTC end correct",
    "K4": "60 min per row, 120 min for the summed autumn row",
    "K5": "Calendar values are integers (CSV and SQLite)",
    "K6": "Each row exactly once, in the file of its local year",
    "K7": "UTC start unique per counting site",
    "K8": "Spring row 02:00 kept, without an invented UTC start",
}

# Pass/fail pattern this review documents. A change in any cell makes the script fail.
EXPECTED = {
    "main_2e6b0a9": {
        "K1": True,
        "K2": False,
        "K3": False,
        "K4": False,
        "K5": True,
        "K6": True,
        "K7": False,
        "K8": False,
    },
    "pr618_on_main": {
        "K1": False,
        "K2": True,
        "K3": False,
        "K4": False,
        "K5": False,
        "K6": False,
        "K7": True,
        "K8": True,
    },
    "proposed": {"K1": True, "K2": True, "K3": True, "K4": True, "K5": True, "K6": True, "K7": True, "K8": True},
    "alt_plus1h": {"K1": True, "K2": True, "K3": False, "K4": False, "K5": True, "K6": True, "K7": True, "K8": True},
}


# --- independent expectations (zoneinfo, not pandas) -------------------------------------


def local_time(date, hhmm):
    return datetime.strptime(f"{date} {hhmm}", "%d.%m.%Y %H:%M")


def classify(naive):
    first, second = naive.replace(tzinfo=ZURICH, fold=0), naive.replace(tzinfo=ZURICH, fold=1)
    if first.utcoffset() == second.utcoffset():
        return "normal"
    round_trip = first.astimezone(UTC).astimezone(ZURICH).replace(tzinfo=None)
    return "ambiguous" if round_trip == naive else "nonexistent"


def expected_start(naive):
    kind = classify(naive)
    if kind == "nonexistent":
        return None  # open question for the data owner; must stay visible
    # an ambiguous start is the first 02:00: the row holds both repeated hours
    return naive.replace(tzinfo=ZURICH, fold=0).astimezone(UTC)


def expected_end(naive):
    # fold=0 gives the first 02:00 in autumn and the changeover instant (01:00 UTC) in spring
    return naive.replace(tzinfo=ZURICH, fold=0).astimezone(UTC)


def portal_reading(naive):
    """How the portal turns naive local time into UTC today (checked against the live API)."""
    while classify(naive) == "nonexistent":
        naive += timedelta(minutes=1)  # shifted to the end of the spring gap
    fold = 1 if classify(naive) == "ambiguous" else 0  # repeated hour read as standard time
    return naive.replace(tzinfo=ZURICH, fold=fold).astimezone(UTC)


def parse_published(value):
    value = (value or "").strip()
    if not value or value == "NaT":
        return None
    if re.search(r"[+-]\d\d:\d\d$", value):
        return datetime.fromisoformat(value).astimezone(UTC)
    return portal_reading(datetime.fromisoformat(value))


# --- running one variant --------------------------------------------------------------------


def run_variant(etl_path, fixture, workdir):
    for name, text in STUBS.items():
        target = workdir / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
    (workdir / "etl.py").write_text(Path(etl_path).read_text(encoding="utf-8"), encoding="utf-8")
    for folder in ("data", "data/datasette", "data_orig"):
        (workdir / folder).mkdir(parents=True, exist_ok=True)
    (workdir / "data_orig" / SOURCE_FILE).write_bytes(Path(fixture).read_bytes())
    proc = subprocess.run(
        [sys.executable, "-I", "-c", RUNNER, str(workdir)],
        cwd=workdir,
        capture_output=True,
        text=True,
        timeout=300,
    )
    return proc


def read_outputs(workdir):
    data = workdir / "data"
    converted = pd.read_csv(data / f"converted_{SOURCE_FILE}", sep=";", dtype=str, keep_default_na=False)
    years = {}
    for path in sorted(data.glob(f"*_{SOURCE_FILE}")):
        prefix = path.name[: -len(SOURCE_FILE) - 1]
        if prefix in ("converted", "truncated"):
            continue
        years[prefix] = pd.read_csv(path, sep=";", dtype=str, keep_default_na=False)  # e.g. "2026" or "2026.0"
    with sqlite3.connect(data / "datasette" / "Velo_Fuss.db") as conn:
        sql_types = [row[0] for row in conn.execute("SELECT DISTINCT typeof(Year) FROM Velo_Fuss")]
    return converted, years, sql_types


# --- checks ---------------------------------------------------------------------------------


def evaluate(fixture_rows, converted, years, sql_types):
    by_key = {(r["Date"], r["TimeFrom"]): r for r in converted.to_dict("records")}
    failures = {key: [] for key in CHECKS}
    starts = []
    for src in fixture_rows:
        key = (src["Date"], src["TimeFrom"])
        label = f"{src['Date']} {src['TimeFrom']}–{src['TimeTo']}"
        out = by_key.get(key)
        if out is None:
            for check in CHECKS:
                failures[check].append(f"{label}: missing from output")
            continue
        local_from = local_time(src["Date"], src["TimeFrom"])
        local_to = local_time(src["Date"], src["TimeTo"]) + timedelta(days=src["TimeTo"] == "00:00")
        want = {
            "Year": local_from.year,
            "Month": local_from.month,
            "Day": local_from.day,
            "Weekday": local_from.weekday(),
            "HourFrom": local_from.hour,
            "DayOfYear": local_from.timetuple().tm_yday,
        }
        got = {}
        for field in CALENDAR:
            try:
                got[field] = int(float(out[field]))
            except ValueError:
                got[field] = None
        wrong = [f"{f} {got[f]} instead of {want[f]}" for f in CALENDAR if got[f] != want[f]]
        if wrong:
            failures["K1"].append(f"{label}: " + ", ".join(wrong))
        bad_format = [f"{f}='{out[f]}'" for f in CALENDAR if not re.fullmatch(r"\d+", out[f])]
        if bad_format:
            failures["K5"].append(f"{label}: " + ", ".join(bad_format))

        start, end = parse_published(out["DateTimeFrom"]), parse_published(out["DateTimeTo"])
        exp_start, exp_end = expected_start(local_from), expected_end(local_to)
        if exp_start is not None and start != exp_start:
            failures["K2"].append(f"{label}: start {fmt(start)} instead of {fmt(exp_start)}")
        if end != exp_end:
            failures["K3"].append(f"{label}: end {fmt(end)} instead of {fmt(exp_end)}")
        if exp_start is not None:
            want_minutes = (exp_end - exp_start).total_seconds() / 60
            got_minutes = None if start is None or end is None else (end - start).total_seconds() / 60
            if got_minutes != want_minutes:
                failures["K4"].append(f"{label}: {minutes(got_minutes)} instead of {minutes(want_minutes)}")
        else:  # the spring row
            if out["ValuesEdited"] != "1" or start is not None:
                failures["K8"].append(f"{label}: start {fmt(start)}, ValuesEdited={out['ValuesEdited']}")
        if start is not None:
            starts.append((start, label))

        homes = [
            year for year, frame in years.items() if ((frame["Date"] == key[0]) & (frame["TimeFrom"] == key[1])).any()
        ]
        count = sum(int(((frame["Date"] == key[0]) & (frame["TimeFrom"] == key[1])).sum()) for frame in years.values())
        if homes != [str(local_from.year)] or count != 1:
            failures["K6"].append(f"{label}: in year file {homes or 'none'} (expected {local_from.year})")

    seen = {}
    for start, label in starts:
        if start in seen:
            failures["K7"].append(f"{label} and {seen[start]}: both {fmt(start)}")
        seen.setdefault(start, label)
    if any(kind != "integer" for kind in sql_types):
        failures["K5"].append(f"SQLite typeof(Year): {', '.join(sql_types)}")
    return failures


def fmt(value):
    return "empty" if value is None else value.strftime("%Y-%m-%d %H:%MZ")


def minutes(value):
    return "empty" if value is None else f"{value:+.0f} min"


def check_portal_model(evidence_path):
    rows = json.loads(Path(evidence_path).read_text(encoding="utf-8"))["rows"]
    mismatches = []
    for row in rows:
        naive_from = local_time(row["date"], row["timefrom"])
        naive_to = naive_from + timedelta(hours=1)  # today's etl.py
        got = (fmt(portal_reading(naive_from)), fmt(portal_reading(naive_to)))
        want = tuple(fmt(datetime.fromisoformat(row[k]).astimezone(UTC)) for k in ("datetimefrom", "datetimeto"))
        if got != want:
            mismatches.append(f"{row['date']} {row['timefrom']}: model {got}, live {want}")
    return len(rows), mismatches


# --- main -----------------------------------------------------------------------------------


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--variants", default=HERE / "variants", type=Path)
    parser.add_argument("--fixture", default=HERE / "fixtures" / SOURCE_FILE, type=Path)
    parser.add_argument("--evidence", default=HERE / "evidence" / "live_api_observations.json", type=Path)
    parser.add_argument("--json", type=Path, help="write the full result as JSON")
    args = parser.parse_args()

    with open(args.fixture, encoding="cp1252", newline="") as handle:
        fixture_rows = list(csv.DictReader(handle, delimiter=";"))

    print("# DST check for data-processing PR #618\n")
    print(f"Python {platform.python_version()}, pandas {pd.__version__}, fixture: {len(fixture_rows)} synthetic rows\n")
    results, ok = {}, True
    paths = {path.stem.removeprefix("etl_"): path for path in args.variants.glob("etl_*.py")}
    order = [name for name in EXPECTED if name in paths] + sorted(set(paths) - set(EXPECTED))
    for name in order:
        etl_path = paths[name]
        with tempfile.TemporaryDirectory(prefix=f"dst_{name}_") as tmp:
            proc = run_variant(etl_path, args.fixture, Path(tmp))
            if proc.returncode != 0:
                results[name] = {"crashed": proc.stderr.strip().splitlines()[-1:]}
                ok = False
                continue
            failures = evaluate(fixture_rows, *read_outputs(Path(tmp)))
        observed = {key: not items for key, items in failures.items()}
        results[name] = {"passed": observed, "failures": failures}
        if name in EXPECTED and observed != EXPECTED[name]:
            ok = False

    names = list(results)
    print("| Check | " + " | ".join(names) + " |")
    print("|---|" + "---|" * len(names))
    for key, text in CHECKS.items():
        cells = []
        for name in names:
            res = results[name]
            cells.append(
                "crash"
                if "crashed" in res
                else ("ok" if res["passed"][key] else f"**{len(res['failures'][key])} finding(s)**")
            )
        print(f"| {key} {text} | " + " | ".join(cells) + " |")

    print("\n## Findings per variant (at most three examples per check)\n")
    for name in names:
        res = results[name]
        print(f"### {name}")
        if "crashed" in res:
            print(f"- crash: {res['crashed']}")
            continue
        for key, items in res["failures"].items():
            if items:
                more = f" (+{len(items) - 3} more)" if len(items) > 3 else ""
                print(f"- {key}: " + "; ".join(items[:3]) + more)
        if not any(res["failures"].values()):
            print("- no findings")
        unexpected = name in EXPECTED and res["passed"] != EXPECTED[name]
        print(f"- compared with the documented pattern: {'DIFFERENT' if unexpected else 'as expected'}\n")

    total, mismatches = check_portal_model(args.evidence)
    ok = ok and not mismatches
    print("## Cross-check against the live API (counting site 815)\n")
    print(
        f"Model 'current code + portal reads local time' reproduces {total - len(mismatches)} of {total} observed intervals."
    )
    for item in mismatches:
        print(f"- {item}")

    if args.json:
        args.json.write_text(
            json.dumps(
                {
                    "python": platform.python_version(),
                    "pandas": pd.__version__,
                    "results": results,
                    "portal_model": {"observations": total, "mismatches": mismatches},
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
    print(f"\nOverall: {'as documented' if ok else 'DIFFERENT'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
