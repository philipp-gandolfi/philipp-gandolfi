"""Build the two candidate fixes from the PR #618 version of etl.py.

proposed    PR #618 + local calendar fields + TimeTo "00:00" rolls over to the next day
alt_plus1h  PR #618 + local calendar fields, but DateTimeTo = DateTimeFrom + 1 hour (the obvious alternative)

Usage: python make_variants.py [variants-dir]   (default: ./variants next to this script)
"""

import sys
from pathlib import Path

variants = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "variants"
pr = (variants / "etl_pr618_on_main.py").read_text(encoding="utf-8")

start = pr.index("    data['DateTimeFrom'] = (")
end = pr.index('    data["DayOfYear"] = data["DateTimeFrom"].dt.dayofyear\n') + len(
    '    data["DayOfYear"] = data["DateTimeFrom"].dt.dayofyear\n'
)
anchor = "def parse_truncate(path, filename):\n"

PROPOSED_FUNC = '''def add_time_columns(data):
    """Add UTC interval bounds and local calendar fields to the hourly counts.

    The counting stations deliver local wall-clock time (Europe/Zurich, with DST):
    - TimeTo "00:00" closes the last hour of a day and therefore belongs to the next calendar day.
    - Autumn: the repeated hour is delivered as one row 02:00-03:00 that contains both hours
      (dataset 100013 description), so it spans 120 minutes in UTC.
    - Spring: 02:00-03:00 does not exist locally; DateTimeFrom stays NaT so the row remains visible.
    Calendar fields (Year ... DayOfYear) stay in local time, exactly as published before.
    """
    local_from = pd.to_datetime(data["Date"] + " " + data["TimeFrom"], format="%d.%m.%Y %H:%M")
    local_to = pd.to_datetime(data["Date"] + " " + data["TimeTo"], format="%d.%m.%Y %H:%M")
    local_to += pd.to_timedelta(data["TimeTo"].eq("00:00").astype(int), unit="D")
    zurich_from = local_from.dt.tz_localize("Europe/Zurich", ambiguous=True, nonexistent="NaT")
    zurich_to = local_to.dt.tz_localize("Europe/Zurich", ambiguous=True, nonexistent="shift_forward")
    data["DateTimeFrom"] = zurich_from.dt.tz_convert("UTC")
    data["DateTimeTo"] = zurich_to.dt.tz_convert("UTC")
    data["Year"] = local_from.dt.year
    data["Month"] = local_from.dt.month
    data["Day"] = local_from.dt.day
    data["Weekday"] = local_from.dt.weekday
    data["HourFrom"] = local_from.dt.hour
    data["DayOfYear"] = local_from.dt.dayofyear
    return data


'''

ALT_FUNC = (
    PROPOSED_FUNC.replace(
        """    local_to = pd.to_datetime(data["Date"] + " " + data["TimeTo"], format="%d.%m.%Y %H:%M")
    local_to += pd.to_timedelta(data["TimeTo"].eq("00:00").astype(int), unit="D")
""",
        "",
    )
    .replace(
        """    zurich_to = local_to.dt.tz_localize("Europe/Zurich", ambiguous=True, nonexistent="shift_forward")
""",
        "",
    )
    .replace(
        """    data["DateTimeTo"] = zurich_to.dt.tz_convert("UTC")
""",
        """    data["DateTimeTo"] = data["DateTimeFrom"] + pd.Timedelta(hours=1)
""",
    )
)
assert ALT_FUNC != PROPOSED_FUNC

CALL = "    data = add_time_columns(data)\n"


def build(func):
    body = pr[:start] + CALL + pr[end:]
    return body.replace(anchor, func + anchor, 1)


(variants / "etl_proposed.py").write_text(build(PROPOSED_FUNC), encoding="utf-8")
(variants / "etl_alt_plus1h.py").write_text(build(ALT_FUNC), encoding="utf-8")
print("written: etl_proposed.py, etl_alt_plus1h.py")

# PR #618 logic, unchanged, wrapped as add_time_columns() so the draft test can run against it
PR_FUNC = "def add_time_columns(data):\n" + pr[start:end] + "    return data\n\n\n"
upstream = variants.parent / "upstream"
upstream.mkdir(exist_ok=True)
(upstream / "etl_pr618_logic.py").write_text(build(PR_FUNC), encoding="utf-8")
print("written: upstream/etl_pr618_logic.py")
