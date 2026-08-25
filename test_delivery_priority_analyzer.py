import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from delivery_priority_analyzer import (
    load_deliveries,
    build_tracking_index,
    search_by_tracking_id,
    shortest_delivery,
    longest_delivery,
    sort_deliveries,
    top_priority_deliveries,
    pending_deliveries,
    deliveries_exceeding_distance,
    generate_delivery_report,
    SAMPLE_DELIVERIES,
)

RAW = [
    {"tracking_id": "TRK-1001", "destination": "Lagos", "distance_km": 24, "priority": 2, "status": "pending"},
    {"tracking_id": "TRK-1002", "destination": "Abuja", "distance_km": 78, "priority": 1, "status": "in_transit"},
    {"tracking_id": "TRK-1003", "destination": "Ibadan", "distance_km": 12, "priority": 3, "status": "pending"},
    {"tracking_id": "TRK-1004", "destination": "Kano", "distance_km": 145, "priority": 1, "status": "pending"},
]


def test_load_deliveries_normalizes_types():
    deliveries = load_deliveries(RAW)
    assert len(deliveries) == 4
    assert isinstance(deliveries[0]["distance_km"], float)
    assert isinstance(deliveries[0]["priority"], int)


def test_load_deliveries_skips_invalid_status():
    bad = RAW + [{"tracking_id": "TRK-BAD", "destination": "X", "distance_km": 1, "priority": 1, "status": "lost"}]
    deliveries = load_deliveries(bad)
    assert len(deliveries) == 4  # bad one skipped


def test_load_deliveries_skips_missing_tracking_id():
    bad = [{"tracking_id": "  ", "destination": "X", "distance_km": 1, "priority": 1, "status": "pending"}]
    assert load_deliveries(bad) == []


def test_build_tracking_index_and_lookup():
    deliveries = load_deliveries(RAW)
    index = build_tracking_index(deliveries)
    found = search_by_tracking_id(index, "TRK-1003")
    assert found is not None
    assert found["destination"] == "Ibadan"


def test_search_by_tracking_id_not_found():
    deliveries = load_deliveries(RAW)
    index = build_tracking_index(deliveries)
    assert search_by_tracking_id(index, "TRK-9999") is None


def test_search_by_tracking_id_empty_raises():
    index = build_tracking_index(load_deliveries(RAW))
    with pytest.raises(ValueError):
        search_by_tracking_id(index, "")


def test_shortest_and_longest_delivery():
    deliveries = load_deliveries(RAW)
    assert shortest_delivery(deliveries)["tracking_id"] == "TRK-1003"
    assert longest_delivery(deliveries)["tracking_id"] == "TRK-1004"


def test_shortest_longest_empty():
    assert shortest_delivery([]) is None
    assert longest_delivery([]) is None


def test_sort_deliveries_by_priority():
    deliveries = load_deliveries(RAW)
    sorted_d = sort_deliveries(deliveries, by="priority")
    priorities = [d["priority"] for d in sorted_d]
    assert priorities == sorted(priorities)


def test_sort_deliveries_by_distance_descending():
    deliveries = load_deliveries(RAW)
    sorted_d = sort_deliveries(deliveries, by="distance", descending=True)
    assert sorted_d[0]["tracking_id"] == "TRK-1004"


def test_sort_deliveries_invalid_criterion_raises():
    deliveries = load_deliveries(RAW)
    with pytest.raises(ValueError):
        sort_deliveries(deliveries, by="not_a_field")


def test_top_priority_deliveries_uses_heapq():
    deliveries = load_deliveries(RAW)
    top2 = top_priority_deliveries(deliveries, n=2)
    assert len(top2) == 2
    assert all(d["priority"] == 1 for d in top2)  # two deliveries share priority 1


def test_pending_deliveries():
    deliveries = load_deliveries(RAW)
    pending = pending_deliveries(deliveries)
    tracking_ids = {d["tracking_id"] for d in pending}
    assert tracking_ids == {"TRK-1001", "TRK-1003", "TRK-1004"}


def test_deliveries_exceeding_distance():
    deliveries = load_deliveries(RAW)
    long_haul = deliveries_exceeding_distance(deliveries, 50)
    tracking_ids = {d["tracking_id"] for d in long_haul}
    assert tracking_ids == {"TRK-1002", "TRK-1004"}


def test_generate_delivery_report_contains_key_sections():
    deliveries = load_deliveries(SAMPLE_DELIVERIES)
    report = generate_delivery_report(deliveries)
    assert "DELIVERY PRIORITY REPORT" in report
    assert "TOP 3 PRIORITY DELIVERIES" in report
    assert "PENDING DELIVERIES" in report
    assert "DELIVERIES EXCEEDING" in report


def test_generate_delivery_report_empty_input():
    assert generate_delivery_report([]) == "No deliveries to report."


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-v"]))
