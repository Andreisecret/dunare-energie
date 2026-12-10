"""Rebuild Novo Selo daily stage and discharge from the EAEMDR PDF manifest."""

import argparse
import csv
import re
import subprocess
import tempfile
from calendar import isleap
from datetime import date, datetime
from pathlib import Path
from urllib.request import urlopen


DATA = Path(__file__).resolve().parent
YEAR_ROW = re.compile(r"^\s*(\d{2}\.\d{2}\.\d{4})\s+([-+]?\d+)\s+(\d+)\s+")
GRID_ROW = re.compile(r"^\s*(\d{1,2})\s+(\d{1,2})\s+([-+\d\s]+)$")


def parse(text, year, field):
    observed = {}
    for line in text.replace("−", "-").splitlines():
        if field == "stage_and_discharge":
            row = YEAR_ROW.match(line)
            if not row:
                continue
            day = datetime.strptime(row[1], "%d.%m.%Y").date()
            values = {"stage": int(row[2]), "discharge": int(row[3])}
        else:
            row = GRID_ROW.fullmatch(line)
            if not row:
                continue
            num, month = map(int, row.groups()[:2])
            if num == 29 and month == 2:
                continue  # These two historical tables end in 2019.
            day = date(year, month, num)
            values = {field: int(row[3].split()[-1])}
        if day.year != year or day in observed:
            raise ValueError(f"Unexpected or duplicate date {day}")
        observed[day] = values
    if len(observed) != 365 + isleap(year):
        raise ValueError(f"Incomplete {year} {field} table ({len(observed)} dates)")
    return observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-dir", type=Path, help="read PDFs saved under their original filenames")
    parser.add_argument("--pdftotext", default="pdftotext", help="Poppler executable")
    parser.add_argument("--output", type=Path, default=DATA / "water_novo_selo.csv")
    args = parser.parse_args()
    observed = {}
    with (DATA / "water_novo_sources.csv").open(newline="", encoding="utf-8-sig") as src:
        for item in csv.DictReader(src):
            url = item["url"]
            if args.pdf_dir is None:
                with urlopen(url, timeout=60) as response:
                    pdf = response.read()
            else:
                pdf = (args.pdf_dir / url.rsplit("/", 1)[-1]).read_bytes()
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "table.pdf"
                path.write_bytes(pdf)
                result = subprocess.run(
                    [args.pdftotext, "-layout", "-enc", "UTF-8", str(path), "-"],
                    check=True, stdout=subprocess.PIPE,
                )
            table = parse(result.stdout.decode("utf-8"), int(item["year"]), item["values"])
            for day, values in table.items():
                observed.setdefault(day, {}).update(values)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", dir=args.output.parent, delete=False
    ) as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["date", "stage_cm", "discharge_m3_s"])
        for day, fields in sorted(observed.items()):
            writer.writerow([day.isoformat(), fields["stage"], fields["discharge"]])
    Path(f.name).replace(args.output)


if __name__ == "__main__":
    main()
