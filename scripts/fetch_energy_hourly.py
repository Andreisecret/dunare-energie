"""Construiește medii zilnice din instantaneele orare de putere hidro din România."""

import argparse
import csv
import io
import math
import subprocess
import tempfile
import zipfile
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime, timedelta
from pathlib import Path


DATASET = "stefancomanita/hourly-electricity-consumption-and-production/4"
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "data" / "energy_ro_daily_mw.csv"


@contextmanager
def open_csv(path):
    if not zipfile.is_zipfile(path):
        with path.open(encoding="utf-8-sig", newline="") as stream:
            yield stream
        return
    with zipfile.ZipFile(path) as archive:
        candidates = [name for name in archive.namelist() if name.lower().endswith(".csv")]
        if len(candidates) != 1:
            raise ValueError(f"Arhiva trebuie să conțină un singur CSV, găsite {candidates}")
        with archive.open(candidates[0]) as member:
            with io.TextIOWrapper(member, encoding="utf-8-sig", newline="") as stream:
                yield stream


def load_hours(stream):
    reader = csv.DictReader(stream)
    if not {"DateTime", "Hydroelectric"}.issubset(reader.fieldnames or []):
        raise ValueError(f"Antet CSV necunoscut: {reader.fieldnames}")
    days = defaultdict(list)
    for row in reader:
        stamp = datetime.fromisoformat(row["DateTime"].strip())
        if stamp.tzinfo is not None or stamp.minute or stamp.second or stamp.microsecond:
            raise ValueError(f"Linia {reader.line_num}: marcaj orar neașteptat {stamp}")
        value = row["Hydroelectric"].strip()
        power = float(value) if value else math.nan
        days[stamp.date()].append((stamp.hour, power))
    if not days:
        raise ValueError("CSV fără observații.")
    return days


def write_daily(days, stream):
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(["date", "hydro_mean_mw", "samples", "distinct_hours", "status"])
    current, last = min(days), max(days)
    while current <= last:
        observations = days.get(current, [])
        hours = {hour for hour, _ in observations}
        # Ultima duminică din martie și octombrie: CSV-ul nu declară UTC sau offset.
        transition = current.month in (3, 10) and current.weekday() == 6 and current.day >= 25
        if transition:
            status = "dst_offset_unknown"
        elif len(hours) != len(observations):
            status = "duplicate_hours"
        elif len(hours) != 24:
            status = "missing_hours"
        elif not all(math.isfinite(value) and value >= 0 for _, value in observations):
            status = "invalid_mw"
        else:
            status = "complete"
        mean = ""
        if status == "complete":
            mean = f"{sum(value for _, value in observations) / len(hours):.3f}"
        writer.writerow([current.isoformat(), mean, len(observations), len(hours), status])
        current += timedelta(days=1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="CSV/ZIP local. Implicit descarcă v4 cu Kaggle CLI.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as temp_dir:
        source = args.input
        if source is None:
            subprocess.run(
                ["kaggle", "datasets", "download", DATASET, "-p", temp_dir], check=True
            )
            archives = list(Path(temp_dir).glob("*.zip"))
            if len(archives) != 1:
                raise ValueError("Descărcarea Kaggle trebuie să conțină o singură arhivă ZIP.")
            source = archives[0]
        with open_csv(source) as stream:
            days = load_hours(stream)
    with tempfile.NamedTemporaryFile(
        mode="w", encoding="utf-8", newline="", dir=args.output.parent, delete=False
    ) as out:
        pending = Path(out.name)
        try:
            write_daily(days, out)
        except BaseException:
            out.close()
            pending.unlink(missing_ok=True)
            raise
    try:
        pending.replace(args.output)
    finally:
        pending.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
