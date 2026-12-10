"""Rebuild the daily Serbian gauge panel from the RHMZ annual PDF reports."""

import argparse
import calendar
import csv
import hashlib
import io
import os
import re
import shutil
import subprocess
import tempfile
import urllib.request
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import urldefrag


DATA = Path(__file__).resolve().parent
COLUMNS = {
    "42095": "prahovo_h_cm",
    "42055": "smederevo_q_m3s",
    "42065": "veliko_gradiste_h_cm",
    "42090": "brza_palanka_h_cm",
}
# ISO dates, comma-separated integers, empty missing values, UTF-8 and LF.
REFERENCE_SHA256 = "a61c433d48dae1b83f7b093f8f734f61950f2399cef46a30f0d5b92ade22f020"


def parse_page(text, year, station):
    """The reports place two station tables side by side on one page."""
    for line in text.splitlines():
        ids = re.findall(r"(?<!\d)4\d{4}(?!\d)", line)
        if station in ids and len(ids) == 2:
            side = ids.index(station)
            break
    else:
        raise ValueError(f"Cannot locate station {station} in the page header")

    daily = {}
    next_day = 1
    for line in text.splitlines():
        cells = line.translate(str.maketrans({"−": "-", "–": "-", "│": "", "●": ""})).split()
        if not cells or cells[0] != str(next_day):
            continue
        months = [m for m in range(1, 13) if next_day <= calendar.monthrange(year, m)[1]]
        width = 1 + len(months)
        if len(cells) != 2 * width or cells[width] != str(next_day):
            continue
        for month, value in zip(months, cells[side * width + 1:(side + 1) * width]):
            daily[date(year, month, next_day)] = "" if value == "-" else str(int(value))
        next_day += 1
        if next_day == 32:
            return daily
    raise ValueError(f"Missing or malformed row for day {next_day}")


def get_pdf(year, url, directory, offline):
    path = directory / f"{year}.pdf"
    if offline:
        if not path.is_file():
            raise FileNotFoundError(f"Missing annual report {path}")
        return path
    with urllib.request.urlopen(url, timeout=90) as response, path.open("wb") as target:
        shutil.copyfileobj(response, target)
    return path


def extract_panel(manifest, directory, offline, executable):
    rows_by_year = defaultdict(list)
    with manifest.open(newline="", encoding="utf-8-sig") as src:
        for row in csv.DictReader(src):
            rows_by_year[int(row["year"])].append(row)

    panel = defaultdict(dict)
    for year, rows in sorted(rows_by_year.items()):
        urls = {urldefrag(row["url"])[0] for row in rows}
        if len(urls) != 1:
            raise ValueError(f"Expected a single annual publication for {year}")
        pdf = get_pdf(year, urls.pop(), directory, offline)
        for row in rows:
            page = row["pdf_page"]
            station = row["station_id"]
            result = subprocess.run(
                [executable, "-f", page, "-l", page, "-layout", "-enc", "UTF-8", str(pdf), "-"],
                stdout=subprocess.PIPE, check=True,
            )
            try:
                values = parse_page(result.stdout.decode("utf-8"), year, station)
            except ValueError as exc:
                raise ValueError(f"{pdf.name}, page {page}, station {station}: {exc}") from exc
            column = COLUMNS[station]
            for day, value in values.items():
                if column in panel[day]:
                    raise ValueError(f"Repeated {column} series on {day}")
                panel[day][column] = value

    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=["date", *COLUMNS.values()], lineterminator="\n")
    writer.writeheader()
    for day, record in sorted(panel.items()):
        writer.writerow({"date": day.isoformat(), **record})
    return buf.getvalue().encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-dir", type=Path, help="Local annual PDFs named YYYY.pdf. If omitted, download from RHMZ.")
    parser.add_argument("--pdftotext", default="pdftotext", help="Path to the Poppler pdftotext executable")
    parser.add_argument("--output", type=Path, default=DATA / "water_serbia.csv")
    parser.add_argument("--check", action="store_true", help="Verify against the study checksum without writing a file")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        content = extract_panel(
            DATA / "water_serbia_sources.csv", args.pdf_dir or Path(tmp),
            args.pdf_dir is not None, args.pdftotext,
        )
    digest = hashlib.sha256(content).hexdigest()
    if args.check:
        if digest != REFERENCE_SHA256:
            raise SystemExit(f"Data differs from the study. Re-extracted SHA-256: {digest}")
        print(f"Verified the published study panel: {digest}")
        return
    args.output.parent.mkdir(exist_ok=True, parents=True)
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(dir=args.output.parent, delete=False) as target:
            tmp_path = Path(target.name)
            target.write(content)
        os.replace(tmp_path, args.output)
    finally:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)
    print(f"{args.output}   SHA-256 {digest}")
    if digest != REFERENCE_SHA256:
        print("The extracted data differs from the study snapshot.")


if __name__ == "__main__":
    main()
