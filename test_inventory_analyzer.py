import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from inventory_analyzer import (
    search_product,
    cheapest_product,
    most_expensive_product,
    cheapest_by_category,
    sort_by_price,
    sort_by_stock,
    sort_by_name,
    out_of_stock_products,
    products_below_price,
    top_n_expensive,
    run_menu,
    DEFAULT_INVENTORY,
)

SAMPLE = [
    {"name": "Wireless Mouse", "category": "Electronics", "price": 14.99, "stock": 42},
    {"name": "Mechanical Keyboard", "category": "Electronics", "price": 59.99, "stock": 0},
    {"name": "Laptop Stand", "category": "Accessories", "price": 24.0, "stock": 15},
    {"name": "Desk Lamp", "category": "Home", "price": 19.5, "stock": 0},
]


def test_default_inventory_has_at_least_ten_products():
    assert len(DEFAULT_INVENTORY) >= 10


def test_search_product_partial_case_insensitive():
    results = search_product(SAMPLE, "mouse")
    assert len(results) == 1
    assert results[0]["name"] == "Wireless Mouse"


def test_search_product_no_match():
    assert search_product(SAMPLE, "nonexistent") == []


def test_search_product_empty_input_raises():
    with pytest.raises(ValueError):
        search_product(SAMPLE, "   ")


def test_search_product_exact_match():
    results = search_product(SAMPLE, "Desk Lamp", exact=True)
    assert len(results) == 1
    results2 = search_product(SAMPLE, "Desk", exact=True)
    assert results2 == []


def test_cheapest_and_most_expensive():
    assert cheapest_product(SAMPLE)["name"] == "Wireless Mouse"
    assert most_expensive_product(SAMPLE)["name"] == "Mechanical Keyboard"


def test_cheapest_and_most_expensive_empty_inventory():
    assert cheapest_product([]) is None
    assert most_expensive_product([]) is None


def test_cheapest_by_category():
    result = cheapest_by_category(SAMPLE)
    assert result["Electronics"]["name"] == "Wireless Mouse"
    assert result["Accessories"]["name"] == "Laptop Stand"
    assert result["Home"]["name"] == "Desk Lamp"


def test_sort_by_price_does_not_mutate_original():
    original_order = [p["name"] for p in SAMPLE]
    sorted_list = sort_by_price(SAMPLE)
    assert [p["name"] for p in SAMPLE] == original_order  # unchanged
    assert sorted_list[0]["name"] == "Wireless Mouse"
    assert sorted_list[-1]["name"] == "Mechanical Keyboard"


def test_sort_by_price_descending():
    sorted_list = sort_by_price(SAMPLE, descending=True)
    assert sorted_list[0]["name"] == "Mechanical Keyboard"


def test_sort_by_stock():
    sorted_list = sort_by_stock(SAMPLE, descending=True)
    assert sorted_list[0]["name"] == "Wireless Mouse"


def test_sort_by_name():
    sorted_list = sort_by_name(SAMPLE)
    assert sorted_list[0]["name"] == "Desk Lamp"


def test_out_of_stock_products():
    oos = out_of_stock_products(SAMPLE)
    names = {p["name"] for p in oos}
    assert names == {"Mechanical Keyboard", "Desk Lamp"}


def test_products_below_price():
    cheap = products_below_price(SAMPLE, 20.0)
    names = {p["name"] for p in cheap}
    assert names == {"Wireless Mouse", "Desk Lamp"}


def test_top_n_expensive():
    top2 = top_n_expensive(SAMPLE, n=2)
    assert [p["name"] for p in top2] == ["Mechanical Keyboard", "Laptop Stand"]


def test_empty_inventory_handles_gracefully():
    assert search_product([], "anything") == []
    assert out_of_stock_products([]) == []
    assert sort_by_price([]) == []


# ---------------------------------------------------------------------------
# Menu loop tests (input/print injected for testability)
# ---------------------------------------------------------------------------
def test_run_menu_exit_immediately():
    inputs = iter(["6"])
    outputs = []
    run_menu(SAMPLE, input_func=lambda _: next(inputs), print_func=outputs.append)
    assert any("Goodbye" in line for line in outputs)


def test_run_menu_invalid_choice_then_exit():
    inputs = iter(["99", "6"])
    outputs = []
    run_menu(SAMPLE, input_func=lambda _: next(inputs), print_func=outputs.append)
    assert any("Invalid choice" in line for line in outputs)


def test_run_menu_search_flow():
    inputs = iter(["1", "mouse", "6"])
    outputs = []
    run_menu(SAMPLE, input_func=lambda _: next(inputs), print_func=outputs.append)
    assert any("Wireless Mouse" in line for line in outputs)


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
