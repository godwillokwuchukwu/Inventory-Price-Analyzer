# Inventory Price Analyzer

## Business Problem
Retailers need fast, reliable answers to everyday operational
questions: Does this product exist? What's cheapest? What's most
expensive? What's out of stock and needs reordering? Doing this by
hand against a spreadsheet doesn't scale and is error-prone. This
project answers those questions programmatically, and extends the same
thinking to a second domain — logistics — with a Delivery Priority
Analyzer.

## Project Objectives
- Practice core algorithms — linear search, `min`/`max`, sorting — on
  realistic business data.
- Build a small, testable CLI tool rather than a one-off script.
- Document *why* each algorithm/data structure was chosen, not just
  that it works.

## Features

### Inventory Price Analyzer (`src/inventory_analyzer.py`)
- Search for a product by name (partial, case-insensitive, or exact)
- Show cheapest / most expensive product
- Show products sorted by price, stock, or name
- Show out-of-stock products
- Filter products below a price threshold, cheapest-per-category, top-N
  most expensive
- Load inventory from JSON or CSV
- Save a full report to a text file
- Interactive CLI menu with input validation

### Delivery Priority Analyzer (`src/delivery_priority_analyzer.py`)
- O(1) average-case lookup by tracking ID via a dict index
- Shortest / longest delivery by distance
- Sort by priority, distance, destination, or status
- Top-priority deliveries via `heapq`
- Pending-delivery and distance-threshold reports
- Structured logging for skipped/invalid records

## Technologies
- Python 3.10+ (standard library only: `csv`, `json`, `heapq`, `logging`)
- `pytest` for automated testing

## Installation
```bash
git clone <this-repo>
cd day-24-basic-algorithms
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Usage
```bash
# Interactive inventory menu (loads data/inventory.json)
python src/inventory_analyzer.py

# Delivery priority report (uses built-in sample data)
python src/delivery_priority_analyzer.py
```

## Sample Output
```
==================================================
DELIVERY PRIORITY REPORT
==================================================
Total deliveries: 7
Shortest: TRK-1006  -> Enugu           8.0 km | priority=4 | status=pending
Longest:  TRK-1004  -> Kano          145.0 km | priority=1 | status=pending

-------------------------------------------------------
TOP 3 PRIORITY DELIVERIES
-------------------------------------------------------
  TRK-1002  -> Abuja           78.0 km | priority=1 | status=in_transit
  TRK-1004  -> Kano           145.0 km | priority=1 | status=pending
  TRK-1001  -> Lagos           24.0 km | priority=2 | status=pending
```

## Algorithmic Complexity
See [`docs/algorithm-notes.md`](docs/algorithm-notes.md) for a full
breakdown of every algorithm used (linear search, dict lookup, `min`/`max`,
`sorted()` vs `.sort()`, `heapq.nsmallest`, filtering, and when binary
search / `bisect` would apply).

Summary:

| Operation                        | Approach          | Complexity        |
|-----------------------------------|--------------------|--------------------|
| Product name search               | Linear search       | O(n)               |
| Tracking ID lookup                | Dict index          | O(1) average       |
| Cheapest / most expensive         | `min()` / `max()`   | O(n)               |
| Sort by price/stock/name/priority | `sorted()`          | O(n log n)         |
| Top-k priority deliveries         | `heapq.nsmallest`   | O(n + k log n)     |
| Out-of-stock / pending / threshold| Filtering           | O(n)               |

## Testing
```bash
pytest tests/ -v
```
20+ tests cover: parsing/normalization, search (including empty/invalid
input), min/max on empty collections, sort correctness and
non-mutation, filtering, the `heapq`-backed top-priority query, and the
interactive menu loop (with `input`/`print` injected for testability).

## Future Improvements
- REST API wrapping both analyzers (e.g. FastAPI)
- Persist inventory/deliveries to a real database once lookup volume or
  concurrent access outgrows an in-memory list/dict
- Add categories-aware CLI menu options and CSV export of reports
- Add `bisect`-based search for a kept-sorted collection, and benchmark
  it against the dict-index approach

## Lessons Learned
Choosing an algorithm is a business decision, not just a coding
exercise: it trades off build cost, lookup cost, and how the data will
actually be queried in practice. A list is fine while operations are
sequential (search/filter/sort everything); the moment repeated
exact-key lookups dominate — as with delivery tracking IDs — a dict (or
a database index) pays for itself. Similarly, reaching for `sorted()`
just to read off a `min()`/`max()`, or reaching for a full sort when
only the top few results are needed (`heapq`), are both easy ways to do
more work than the problem actually requires.
