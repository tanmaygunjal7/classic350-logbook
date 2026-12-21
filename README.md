# Classic 350 Logbook

A small, original Python CLI to track fuel and service history for my
Royal Enfield Classic 350 (Redditch Red, BS4).

Built while learning Python — classes, CSV storage, `argparse`, and unit tests.
No external dependencies.

## Usage

```bash
# Log a fuel fill
python3 logbook.py fuel --odo 4200 --litres 8.5 --price 104.2

# Log a service
python3 logbook.py service --odo 4500 --note "Oil change"

# See totals + mileage (km/L, calculated between fills)
python3 logbook.py stats
```

Data is stored locally in `logbook.csv` (created on first entry).

## Tests

```bash
python3 -m unittest -v
```

## Roadmap

- [ ] Next-service reminder based on km since last service
- [ ] Monthly cost summary
- [ ] Export a simple HTML report
