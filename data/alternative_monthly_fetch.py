"""Export national monthly hydro generation from the public Ember/WPM bulk CSV."""

import argparse
import csv
import io
from contextlib import contextmanager
from decimal import Decimal
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


SOURCE = "https://worldpowermonitor.com/data/files/ember-monthly-generation.csv"
COUNTRIES = {
    "AUT": "AT", "BGR": "BG", "DEU": "DE", "HRV": "HR", "HUN": "HU",
    "MDA": "MD", "ROU": "RO", "SRB": "RS", "SVK": "SK", "UKR": "UA",
}
FIELDS = ("month", "country", "hydro_gwh", "source", "source_url")


@contextmanager
def open_data(source_file):
    if source_file:
        with source_file.open(encoding="utf-8-sig", newline="") as stream:
            yield stream
    else:
        with urlopen(SOURCE, timeout=120) as response:
            with io.TextIOWrapper(response, encoding="utf-8-sig", newline="") as stream:
                yield stream


def extract(stream):
    rows = {}
    for row in csv.DictReader(stream):
        country = COUNTRIES.get(row["iso3"])
        month = row["month"]
        if not country or not "2019-01" <= month <= "2025-12":
            continue
        if row["metric"] != "generation" or row["fuel"] != "hydro":
            continue
        if row["unit"] != "TWh" or (country, month) in rows:
            raise ValueError(f"Unexpected unit or repeated country-month: {country} {month}")
        generation = Decimal(row["value"]) * 1000
        if not generation.is_finite() or generation < 0:
            raise ValueError(f"Invalid hydro generation: {country} {month}")
        rows[country, month] = (month, country, format(generation, "f"), "Ember", SOURCE)
    if {country for country, month in rows} != set(COUNTRIES.values()):
        raise ValueError("Check upstream country coverage before replacing the output.")
    return [rows[key] for key in sorted(rows)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-file", type=Path, help="Local copy of the documented WPM bulk CSV")
    parser.add_argument("--output", type=Path, required=True, help="Destination CSV for this vintage")
    args = parser.parse_args()
    with open_data(args.source_file) as data:
        rows = extract(data)
    with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=args.output.parent,
                           delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with temporary_path.open("w", encoding="utf-8", newline="") as result:
            writer = csv.writer(result, lineterminator="\n")
            writer.writerow(FIELDS)
            writer.writerows(rows)
        temporary_path.replace(args.output)
    finally:
        temporary_path.unlink(missing_ok=True)
    print(f"{len(rows)} country-months written to {args.output}")


if __name__ == "__main__":
    main()
