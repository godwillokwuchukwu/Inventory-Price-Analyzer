"""
inventory_analyzer.py
======================
Inventory Price Analyzer

A small command-line application that analyzes a retailer's product
inventory: search, min/max price, sorting, and out-of-stock reporting.

Product shape:
    {
        "name": "Wireless Mouse",
        "category": "Electronics",
        "price": 14.99,
        "stock": 42,
    }

Design notes
------------
- A **list** of dicts is used because the whole inventory is typically
  processed sequentially (search, sort, filter) rather than looked up
  by a single key millions of times. If exact-name lookups became the
  dominant operation on a large catalog, a dict keyed by product name
  (or a database index) would be a better fit than linear search.
- ``min()`` / ``max()`` with a ``key=`` function are used instead of
  sorting the whole list, since finding an extreme value only needs a
  single O(n) pass, while sorting costs O(n log n).
- ``sorted()`` is used instead of ``list.sort()`` so callers get a new
  list back and the original inventory order is preserved for reuse
  elsewhere in the program.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Optional


# ---------------------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------------------
def load_inventory_from_json(filepath: str) -> list[dict]:
    """Load the product inventory from a JSON file."""
    path = Path(filepath)
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    return [_normalize_product(p) for p in data]


def load_inventory_from_csv(filepath: str) -> list[dict]:
    """
    Load the product inventory from a CSV file.

    Expected columns: name, category, price, stock
    """
    path = Path(filepath)
    products = []
    with path.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                products.append(
                    _normalize_product(
                        {
                            "name": row["name"],
                            "category": row.get("category", "Uncategorized"),
                            "price": row["price"],
                            "stock": row["stock"],
                        }
                    )
                )
            except (KeyError, ValueError) as exc:
                print(f"[load_inventory_from_csv] Skipping bad row {row!r}: {exc}")
    return products


def _normalize_product(product: dict) -> dict:
    """Coerce price/stock to correct types and validate required fields."""
    if "name" not in product or not str(product["name"]).strip():
        raise ValueError("Product is missing a valid name")

    return {
        "name": str(product["name"]).strip(),
        "category": str(product.get("category", "Uncategorized")).strip() or "Uncategorized",
        "price": round(float(product["price"]), 2),
        "stock": int(product["stock"]),
    }


DEFAULT_INVENTORY: list[dict] = [
    {"name": "Wireless Mouse", "category": "Electronics", "price": 14.99, "stock": 42},
    {"name": "Mechanical Keyboard", "category": "Electronics", "price": 59.99, "stock": 0},
    {"name": "USB-C Cable", "category": "Electronics", "price": 6.5, "stock": 120},
    {"name": "Laptop Stand", "category": "Accessories", "price": 24.0, "stock": 15},
    {"name": "Noise Cancelling Headphones", "category": "Electronics", "price": 129.99, "stock": 8},
    {"name": "Desk Lamp", "category": "Home", "price": 19.5, "stock": 0},
    {"name": "Webcam 1080p", "category": "Electronics", "price": 34.75, "stock": 27},
    {"name": "Ergonomic Chair", "category": "Furniture", "price": 189.0, "stock": 3},
    {"name": "Standing Desk", "category": "Furniture", "price": 349.99, "stock": 0},
    {"name": "Bluetooth Speaker", "category": "Electronics", "price": 45.0, "stock": 33},
    {"name": "Phone Charger", "category": "Electronics", "price": 9.99, "stock": 200},
]


# ---------------------------------------------------------------------------
# Searching
# ---------------------------------------------------------------------------
def search_product(inventory: list[dict], name: str, *, exact: bool = False) -> list[dict]:
    """
    Linear search for products by name (case-insensitive).

    By default this is a partial/substring match (Improvement: search by
    partial name). Pass ``exact=True`` for an exact case-insensitive match.
    Raises ValueError on empty/invalid search terms so callers can surface
    a clear validation message.
    """
    if not name or not name.strip():
        raise ValueError("Search term cannot be empty")

    term = name.strip().lower()
    if exact:
        return [p for p in inventory if p["name"].lower() == term]
    return [p for p in inventory if term in p["name"].lower()]


# ---------------------------------------------------------------------------
# Min / max
# ---------------------------------------------------------------------------
def cheapest_product(inventory: list[dict]) -> Optional[dict]:
    """Return the cheapest product, or None if the inventory is empty."""
    if not inventory:
        return None
    return min(inventory, key=lambda p: p["price"])


def most_expensive_product(inventory: list[dict]) -> Optional[dict]:
    """Return the most expensive product, or None if the inventory is empty."""
    if not inventory:
        return None
    return max(inventory, key=lambda p: p["price"])


def cheapest_by_category(inventory: list[dict]) -> dict[str, dict]:
    """Improvement: cheapest product per category."""
    result: dict[str, dict] = {}
    for product in inventory:
        category = product["category"]
        if category not in result or product["price"] < result[category]["price"]:
            result[category] = product
    return result


# ---------------------------------------------------------------------------
# Sorting
# ---------------------------------------------------------------------------
def sort_by_price(inventory: list[dict], *, descending: bool = False) -> list[dict]:
    """Return a NEW list of products sorted by price (ascending by default)."""
    return sorted(inventory, key=lambda p: p["price"], reverse=descending)


def sort_by_stock(inventory: list[dict], *, descending: bool = False) -> list[dict]:
    """Improvement: sort by stock quantity."""
    return sorted(inventory, key=lambda p: p["stock"], reverse=descending)


def sort_by_name(inventory: list[dict], *, descending: bool = False) -> list[dict]:
    """Improvement: sort alphabetically by name."""
    return sorted(inventory, key=lambda p: p["name"].lower(), reverse=descending)


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------
def out_of_stock_products(inventory: list[dict]) -> list[dict]:
    """Return products with zero stock."""
    return [p for p in inventory if p["stock"] == 0]


def products_below_price(inventory: list[dict], max_price: float) -> list[dict]:
    """Improvement: return products priced at or below a threshold."""
    return [p for p in inventory if p["price"] <= max_price]


def top_n_expensive(inventory: list[dict], n: int = 3) -> list[dict]:
    """Return the n most expensive products, most expensive first."""
    return sort_by_price(inventory, descending=True)[:n]


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------
def format_product(product: dict) -> str:
    stock_note = " (OUT OF STOCK)" if product["stock"] == 0 else ""
    return f"{product['name']:<30} ${product['price']:>8.2f}  stock={product['stock']:<5}{stock_note}"


def save_report_to_file(inventory: list[dict], filepath: str) -> None:
    """Improvement: save a full inventory report to a text file."""
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)

    lines = ["INVENTORY REPORT", "=" * 50]

    cheapest = cheapest_product(inventory)
    priciest = most_expensive_product(inventory)
    lines.append(f"Cheapest: {format_product(cheapest)}" if cheapest else "Cheapest: n/a")
    lines.append(f"Most expensive: {format_product(priciest)}" if priciest else "Most expensive: n/a")
    lines.append("")

    lines.append("Sorted by price:")
    for p in sort_by_price(inventory):
        lines.append(f"  {format_product(p)}")

    lines.append("")
    lines.append("Out of stock:")
    oos = out_of_stock_products(inventory)
    if oos:
        for p in oos:
            lines.append(f"  {format_product(p)}")
    else:
        lines.append("  None")

    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# CLI menu
# ---------------------------------------------------------------------------
MENU_TEXT = """
1. Search for a product
2. Show cheapest product
3. Show most expensive product
4. Show products sorted by price
5. Show out-of-stock products
6. Exit
"""


def run_menu(inventory: list[dict], input_func=input, print_func=print) -> None:
    """
    Interactive CLI loop. ``input_func``/``print_func`` are injectable so
    the menu logic can be unit tested without real stdin/stdout.
    """
    while True:
        print_func(MENU_TEXT)
        choice = input_func("Choose an option (1-6): ").strip()

        if choice == "1":
            term = input_func("Enter a product name to search: ")
            try:
                results = search_product(inventory, term)
            except ValueError as exc:
                print_func(f"Invalid input: {exc}")
                continue
            if results:
                for p in results:
                    print_func(format_product(p))
            else:
                print_func("No matching products found.")

        elif choice == "2":
            cheapest = cheapest_product(inventory)
            print_func(format_product(cheapest) if cheapest else "Inventory is empty.")

        elif choice == "3":
            priciest = most_expensive_product(inventory)
            print_func(format_product(priciest) if priciest else "Inventory is empty.")

        elif choice == "4":
            for p in sort_by_price(inventory):
                print_func(format_product(p))

        elif choice == "5":
            oos = out_of_stock_products(inventory)
            if oos:
                for p in oos:
                    print_func(format_product(p))
            else:
                print_func("No out-of-stock products.")

        elif choice == "6":
            print_func("Goodbye!")
            break

        else:
            print_func("Invalid choice. Please select an option between 1 and 6.")


if __name__ == "__main__":
    data_path = Path(__file__).resolve().parent.parent / "data" / "inventory.json"
    try:
        inventory = load_inventory_from_json(str(data_path))
    except FileNotFoundError:
        inventory = DEFAULT_INVENTORY

    run_menu(inventory)
