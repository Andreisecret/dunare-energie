"""Rebuild local daily day-ahead price series from published delivery-day tables."""

import argparse
import csv
import io
import re
import time
from bisect import bisect_right
from datetime import date, timedelta
from decimal import Decimal
from html.parser import HTMLParser
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
MARKETS = {
    "RO": "romania", "HU": "hungary", "AT": "austria", "BG": "bulgaria",
    "DE": "germany", "FR": "france", "ES": "spain", "NL": "netherlands",
}


class TableRows(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows = []
        self.cells = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.cells = []
        elif tag in ("td", "th") and self.cells is not None:
            self.cell = []

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.cells.append(" ".join(" ".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.cells is not None:
            self.rows.append(self.cells)
            self.cells = None


def fetch(url):
    req = Request(url, headers={"User-Agent": "DanubeResearch/1.0", "Accept-Language": "en"})
    for attempt in range(3):
        try:
            with urlopen(req, timeout=60) as response:
                return response.read().decode("utf-8-sig")
        except HTTPError as exc:
            if attempt == 2 or exc.code not in (429, 500, 502, 503, 504):
                raise
            retry_after = exc.headers.get("Retry-After", "")
            delay = int(retry_after) if retry_after.isdigit() else 0
            time.sleep(max(delay, 2 ** (attempt + 1)))
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
            time.sleep(2 ** (attempt + 1))


def ecb_rates(currency, first, last):
    # Include the last available reference before New Year's Day.
    start = date(first - 1, 12, 15)
    endpoint = "https://data-api.ecb.europa.eu/service/data/EXR"
    url = f"{endpoint}/D.{currency}.EUR.SP00.A?startPeriod={start}&endPeriod={last}-12-31&format=csvdata"
    rows = csv.DictReader(io.StringIO(fetch(url)))
    rates = {date.fromisoformat(r["TIME_PERIOD"]): Decimal(r["OBS_VALUE"])
             for r in rows if r["OBS_VALUE"]}
    if not rates:
        raise ValueError(f"No ECB reference rates for {currency}")
    return sorted(rates), rates


def convert(amount, unit, day, rates, first, last):
    if unit == "ct/kWh":
        return amount * 10
    if unit in ("EUR/MWh", "€/MWh"):
        return amount
    if unit in ("EUR/kWh", "€/kWh"):
        return amount * 1000
    currency, base = unit.split("/")
    if currency == "BGN" and day < date(2026, 1, 1):
        return amount * (1000 if base == "kWh" else 1) / Decimal("1.95583")
    if currency not in rates:
        rates[currency] = ecb_rates(currency, first, last)
    days, fx = rates[currency]
    latest = bisect_right(days, day - timedelta(days=1)) - 1
    if latest < 0 or (day - days[latest]).days > 7:
        raise ValueError(f"Missing prior ECB fixing for {day} {currency}")
    return amount * (1000 if base == "kWh" else 1) / fx[days[latest]]


def daily_rows(text, year, month):
    parser = TableRows()
    parser.feed(text)
    for row in parser.rows:
        if len(row) < 3 or row[2] != "Complete":
            continue
        day = re.match(r"(\d{1,2})\s+[A-Za-z]+", row[0])
        price = re.search(r"([−\-]?\d[\d,.]*)\s*(ct/kWh|[A-Z]{3}/(?:MWh|kWh)|€/(?:MWh|kWh))", row[1])
        if day and price:
            amount = Decimal(price[1].replace("−", "-").replace(",", ""))
            yield date(year, month, int(day[1])), amount, price[2]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default=2019, type=int)
    parser.add_argument("--end", default=2025, type=int)
    parser.add_argument("--output", type=Path, default=ROOT / "price_daily.csv")
    args = parser.parse_args()
    if args.end < args.start:
        parser.error("--end must be at least --start")
    rates, records = {}, {}
    for zone, slug in MARKETS.items():
        for year in range(args.start, args.end + 1):
            for month in range(1, 13):
                url = f"https://kwhprice.eu/en/{slug}/{year}-{month:02d}"
                monthly = list(daily_rows(fetch(url), year, month))
                if not monthly:
                    raise ValueError(f"No complete daily prices found. Check the source table at {url}")
                for day, amount, unit in monthly:
                    key = (day, zone)
                    if key in records:
                        raise ValueError(f"Duplicate observation at {key}")
                    eur = convert(amount, unit, day, rates, args.start, args.end)
                    records[key] = f"{eur:.4f}"
                time.sleep(0.5)
    tmp = args.output.with_name(args.output.name + ".tmp")
    with tmp.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["date", "zone", "eur_mwh"])
        for (day, zone), value in sorted(records.items()):
            writer.writerow([day, zone, value])
    tmp.replace(args.output)
    print(f"{len(records)} price observations: {args.output}")


if __name__ == "__main__":
    main()
