#!/usr/bin/env python3
"""Write the synthetic source file fixtures/Velo_Fuss_Count.csv.

The counts are invented. The time structure copies what the published dataset 100013
shows around midnight and the two clock changes (checked on 4 December 2026, see
evidence/live_api_observations.json):

- every day has 24 rows, the last one runs 23:00-00:00 (TimeTo "00:00");
- spring (29.03.2026): a row 02:00-03:00 exists and is flagged ValuesEdited=1;
- autumn (25.10.2026): one row 02:00-03:00 that holds both repeated hours
  (dataset description: "werden die Zähldaten der beiden Stunden zusammengezählt").

Format as read by mobilitaet_verkehrszaehldaten/etl.py: semicolon separated, cp1252.
"""

import csv
from pathlib import Path

HEADER = [
    "SiteCode",
    "SiteName",
    "DirectionName",
    "LaneCode",
    "LaneName",
    "Date",
    "TimeFrom",
    "TimeTo",
    "ValuesApproved",
    "ValuesEdited",
    "TrafficType",
    "Total",
]
SITE = ["990", "990 Synthetische Testzählstelle", "Richtung Test", "1", "S1"]
DAYS = ["31.12.2025", "01.01.2026", "29.03.2026", "25.10.2026"]


def rows():
    for date in DAYS:
        for hour in range(24):
            time_from = f"{hour:02d}:00"
            time_to = f"{(hour + 1) % 24:02d}:00"
            total = 10 + hour  # invented, easy to recognise
            edited = 0
            if date == "29.03.2026" and hour == 2:
                edited = 1  # substitute value for the hour that does not exist locally
            if date == "25.10.2026" and hour == 2:
                total = 2 * total  # two repeated hours summed into one row
            yield [*SITE, date, time_from, time_to, "1", str(edited), "FV", str(total)]


def main():
    target = Path(__file__).with_name("fixtures") / "Velo_Fuss_Count.csv"
    target.parent.mkdir(exist_ok=True)
    with target.open("w", newline="", encoding="cp1252") as handle:
        writer = csv.writer(handle, delimiter=";", lineterminator="\r\n")
        writer.writerow(HEADER)
        writer.writerows(rows())
    print(f"written {target} ({sum(1 for _ in rows())} rows)")


if __name__ == "__main__":
    main()
