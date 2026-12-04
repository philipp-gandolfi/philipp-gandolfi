"""Regression test for the time columns in mobilitaet_verkehrszaehldaten (PR #618).

Draft, to sit next to etl.py in mobilitaet_verkehrszaehldaten/. Synthetic rows; the time structure
follows dataset 100013: TimeTo "00:00" closes the last hour of a day, the autumn
changeover day has one row 02:00-03:00 with both repeated hours, and in spring a
substitute row 02:00-03:00 exists although that local hour does not.
"""

import pandas as pd
import pytest
from etl import add_time_columns


def rows(*items):
    return pd.DataFrame(items, columns=["Date", "TimeFrom", "TimeTo"])


def utc(text):
    return pd.Timestamp(text, tz="UTC")


@pytest.mark.parametrize(
    ("date", "time_from", "time_to", "start", "end"),
    [
        ("03.02.2026", "00:00", "01:00", "2026-02-02 23:00", "2026-02-03 00:00"),  # local midnight
        ("03.02.2026", "23:00", "00:00", "2026-02-03 22:00", "2026-02-03 23:00"),  # ends on the next day
        ("29.03.2026", "01:00", "02:00", "2026-03-29 00:00", "2026-03-29 01:00"),  # ends at the spring change
        ("29.03.2026", "03:00", "04:00", "2026-03-29 01:00", "2026-03-29 02:00"),  # first summer-time hour
        ("25.10.2026", "01:00", "02:00", "2026-10-24 23:00", "2026-10-25 00:00"),  # ends at the first 02:00
        ("25.10.2026", "02:00", "03:00", "2026-10-25 00:00", "2026-10-25 02:00"),  # both repeated hours
        ("27.06.2026", "23:00", "00:00", "2026-06-27 21:00", "2026-06-27 22:00"),  # summer, ends next day
    ],
)
def test_utc_interval(date, time_from, time_to, start, end):
    out = add_time_columns(rows((date, time_from, time_to)))
    assert out.loc[0, "DateTimeFrom"] == utc(start)
    assert out.loc[0, "DateTimeTo"] == utc(end)


def test_calendar_fields_stay_local_and_integer():
    out = add_time_columns(rows(("01.01.2026", "00:00", "01:00"), ("29.03.2026", "02:00", "03:00")))
    fields = ["Year", "Month", "Day", "Weekday", "HourFrom", "DayOfYear"]
    assert out[fields].values.tolist() == [[2026, 1, 1, 3, 0, 1], [2026, 3, 29, 6, 2, 88]]
    assert all(out[field].dtype.kind == "i" for field in fields)  # no "2026.0" in files or file names


def test_spring_substitute_row_stays_visible():
    # Pending decision of the data owner: keep, drop or move this substitute value.
    out = add_time_columns(rows(("29.03.2026", "02:00", "03:00")))
    assert pd.isna(out.loc[0, "DateTimeFrom"])
    assert out.loc[0, "DateTimeTo"] == utc("2026-03-29 01:00")
