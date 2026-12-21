"""Classic 350 Logbook — a small, original Python CLI by Tanmay Gunjal.

Track fuel fills and services for one bike, stored in a local CSV.
No dependencies. Python 3.10+.

Examples:
    python3 logbook.py fuel --odo 4200 --litres 8.5 --price 104.2
    python3 logbook.py service --odo 4500 --note "Oil change"
    python3 logbook.py stats
"""
from __future__ import annotations

import argparse
import csv
import os
from dataclasses import dataclass
from datetime import date

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logbook.csv")
FIELDS = ["date", "kind", "odo_km", "litres", "price_per_litre", "note"]


@dataclass
class Entry:
    date: str
    kind: str  # "fuel" or "service"
    odo_km: float
    litres: float = 0.0
    price_per_litre: float = 0.0
    note: str = ""

    @property
    def cost(self) -> float:
        return round(self.litres * self.price_per_litre, 2)


def load(path: str = DATA_FILE) -> list[Entry]:
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return [
            Entry(
                date=r["date"], kind=r["kind"], odo_km=float(r["odo_km"]),
                litres=float(r["litres"] or 0),
                price_per_litre=float(r["price_per_litre"] or 0),
                note=r.get("note", ""),
            )
            for r in csv.DictReader(f)
        ]


def save(entries: list[Entry], path: str = DATA_FILE) -> None:
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for e in entries:
            w.writerow({k: getattr(e, k) for k in FIELDS})


def mileage(entries: list[Entry]) -> float | None:
    """km/litre between the first and last fuel fills (needs 2+ fills)."""
    fills = sorted((e for e in entries if e.kind == "fuel"), key=lambda e: e.odo_km)
    if len(fills) < 2:
        return None
    distance = fills[-1].odo_km - fills[0].odo_km
    fuel_used = sum(e.litres for e in fills[1:])  # fuel added after the first fill
    return round(distance / fuel_used, 2) if fuel_used > 0 and distance > 0 else None


def stats(entries: list[Entry]) -> dict:
    fills = [e for e in entries if e.kind == "fuel"]
    return {
        "entries": len(entries),
        "fuel_fills": len(fills),
        "total_litres": round(sum(e.litres for e in fills), 2),
        "total_fuel_cost_inr": round(sum(e.cost for e in fills), 2),
        "mileage_km_per_litre": mileage(entries),
        "last_odo_km": max((e.odo_km for e in entries), default=None),
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Classic 350 Logbook")
    sub = p.add_subparsers(dest="cmd", required=True)

    f = sub.add_parser("fuel", help="Log a fuel fill")
    f.add_argument("--odo", type=float, required=True, help="Odometer reading in km")
    f.add_argument("--litres", type=float, required=True)
    f.add_argument("--price", type=float, required=True, help="Price per litre (INR)")
    f.add_argument("--note", default="")

    s = sub.add_parser("service", help="Log a service / maintenance note")
    s.add_argument("--odo", type=float, required=True)
    s.add_argument("--note", required=True)

    sub.add_parser("stats", help="Show totals and mileage")

    args = p.parse_args()
    entries = load()

    if args.cmd == "fuel":
        if args.litres <= 0 or args.price <= 0:
            p.error("litres and price must be positive")
        e = Entry(str(date.today()), "fuel", args.odo, args.litres, args.price, args.note)
        entries.append(e)
        save(entries)
        print(f"Logged: {e.litres} L at ₹{e.price_per_litre}/L = ₹{e.cost} (odo {e.odo_km:g} km)")
    elif args.cmd == "service":
        entries.append(Entry(str(date.today()), "service", args.odo, note=args.note))
        save(entries)
        print(f"Logged service at {args.odo:g} km: {args.note}")
    else:
        st = stats(entries)
        print("Classic 350 — Logbook")
        print(f"  Entries:        {st['entries']} ({st['fuel_fills']} fuel fills)")
        print(f"  Total fuel:     {st['total_litres']} L  (₹{st['total_fuel_cost_inr']})")
        m = st["mileage_km_per_litre"]
        print(f"  Mileage:        {m} km/L" if m else "  Mileage:        log 2+ fills to calculate")
        print(f"  Last odometer:  {st['last_odo_km']} km" if st["last_odo_km"] else "  Last odometer:  —")


if __name__ == "__main__":
    main()
