"""
delivery_priority_analyzer.py
==============================
Delivery Priority Analyzer (Advanced Challenge)

Manages a set of logistics deliveries, supporting fast lookup by
tracking ID, priority-based ranking (via heapq), distance-based
sorting/filtering, and pending-delivery reporting.

Delivery shape:
    {
        "tracking_id": "TRK-1001",
        "destination": "Lagos",
        "distance_km": 24,
        "priority": 2,       # lower number = higher priority
        "status": "pending",
    }

Design notes
------------
- Tracking-ID lookups are backed by a **dict** (``build_tracking_index``)
  so repeated exact lookups are O(1) average case instead of O(n) linear
  scans -- this matters once the delivery volume grows large and lookups
  are the dominant operation (unlike the inventory analyzer, where
  sequential processing dominates).
- ``heapq`` is used for "top-priority" queries because pulling the k
  smallest-priority items via a heap is O(n + k log n), cheaper than
  fully sorting the whole list (O(n log n)) when k is small relative to n.
- ``min()`` / ``max()`` are still used for single shortest/longest lookups
  for the same reason as the inventory analyzer: one O(n) pass beats a
  full O(n log n) sort when only one extreme value is needed.
"""

from __future__ import annotations

import heapq
import logging
from typing import Optional

logger = logging.getLogger("delivery_priority_analyzer")
if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
    logger.addHandler(handler)
logger.setLevel(logging.INFO)

VALID_STATUSES = {"pending", "in_transit", "delivered", "cancelled"}


# ---------------------------------------------------------------------------
# Validation / normalization
# ---------------------------------------------------------------------------
def _normalize_delivery(delivery: dict) -> dict:
    tracking_id = str(delivery["tracking_id"]).strip()
    if not tracking_id:
        raise ValueError("Delivery is missing a valid tracking_id")

    status = str(delivery.get("status", "pending")).strip().lower()
    if status not in VALID_STATUSES:
        raise ValueError(f"Invalid status: {status!r}")

    return {
        "tracking_id": tracking_id,
        "destination": str(delivery.get("destination", "Unknown")).strip() or "Unknown",
        "distance_km": float(delivery["distance_km"]),
        "priority": int(delivery["priority"]),
        "status": status,
    }


def load_deliveries(raw_deliveries: list[dict]) -> list[dict]:
    """Validate and normalize a list of raw delivery dicts."""
    deliveries = []
    for i, raw in enumerate(raw_deliveries):
        try:
            deliveries.append(_normalize_delivery(raw))
        except (KeyError, ValueError) as exc:
            logger.warning("Skipping invalid delivery at index %d: %s", i, exc)
    return deliveries


# ---------------------------------------------------------------------------
# Dict-backed tracking-ID lookup -- O(1) average case
# ---------------------------------------------------------------------------
def build_tracking_index(deliveries: list[dict]) -> dict[str, dict]:
    """Build a tracking_id -> delivery dict for fast repeated lookups."""
    return {d["tracking_id"]: d for d in deliveries}


def search_by_tracking_id(index: dict[str, dict], tracking_id: str) -> Optional[dict]:
    """O(1) average-case lookup using the prebuilt tracking index."""
    if not tracking_id or not tracking_id.strip():
        raise ValueError("Tracking ID cannot be empty")
    return index.get(tracking_id.strip())


# ---------------------------------------------------------------------------
# Min / max
# ---------------------------------------------------------------------------
def shortest_delivery(deliveries: list[dict]) -> Optional[dict]:
    """Return the delivery with the smallest distance_km."""
    if not deliveries:
        return None
    return min(deliveries, key=lambda d: d["distance_km"])


def longest_delivery(deliveries: list[dict]) -> Optional[dict]:
    """Return the delivery with the largest distance_km."""
    if not deliveries:
        return None
    return max(deliveries, key=lambda d: d["distance_km"])


# ---------------------------------------------------------------------------
# Sorting (supports multiple criteria)
# ---------------------------------------------------------------------------
def sort_deliveries(deliveries: list[dict], *, by: str = "priority",
                     descending: bool = False) -> list[dict]:
    """
    Sort deliveries by a chosen criterion: 'priority', 'distance',
    'destination', or 'status'.
    """
    key_funcs = {
        "priority": lambda d: d["priority"],
        "distance": lambda d: d["distance_km"],
        "destination": lambda d: d["destination"].lower(),
        "status": lambda d: d["status"],
    }
    if by not in key_funcs:
        raise ValueError(f"Unknown sort criterion: {by!r}. Choose from {list(key_funcs)}")

    return sorted(deliveries, key=key_funcs[by], reverse=descending)


# ---------------------------------------------------------------------------
# heapq-backed top-priority queries
# ---------------------------------------------------------------------------
def top_priority_deliveries(deliveries: list[dict], n: int = 3) -> list[dict]:
    """
    Return the n highest-priority deliveries (lowest 'priority' number
    = most urgent) using heapq.nsmallest, which is cheaper than a full
    sort when n is small relative to the total number of deliveries.
    """
    return heapq.nsmallest(n, deliveries, key=lambda d: d["priority"])


# ---------------------------------------------------------------------------
# Filtering
# ---------------------------------------------------------------------------
def pending_deliveries(deliveries: list[dict]) -> list[dict]:
    """Return deliveries with status == 'pending'."""
    return [d for d in deliveries if d["status"] == "pending"]


def deliveries_exceeding_distance(deliveries: list[dict], threshold_km: float) -> list[dict]:
    """Return deliveries whose distance exceeds the given threshold."""
    return [d for d in deliveries if d["distance_km"] > threshold_km]


# ---------------------------------------------------------------------------
# Reporting
# ---------------------------------------------------------------------------
def format_delivery(delivery: dict) -> str:
    return (f"{delivery['tracking_id']:<10} -> {delivery['destination']:<12} "
            f"{delivery['distance_km']:>6.1f} km | priority={delivery['priority']} "
            f"| status={delivery['status']}")


def generate_delivery_report(deliveries: list[dict], distance_threshold_km: float = 50.0) -> str:
    """Build a formatted summary report of the delivery dataset."""
    if not deliveries:
        return "No deliveries to report."

    lines = []
    lines.append("=" * 55)
    lines.append("DELIVERY PRIORITY REPORT")
    lines.append("=" * 55)
    lines.append(f"Total deliveries: {len(deliveries)}")

    shortest = shortest_delivery(deliveries)
    longest = longest_delivery(deliveries)
    lines.append(f"Shortest: {format_delivery(shortest)}")
    lines.append(f"Longest:  {format_delivery(longest)}")

    lines.append("")
    lines.append("-" * 55)
    lines.append("TOP 3 PRIORITY DELIVERIES")
    lines.append("-" * 55)
    for d in top_priority_deliveries(deliveries, n=3):
        lines.append(f"  {format_delivery(d)}")

    lines.append("")
    lines.append("-" * 55)
    lines.append("PENDING DELIVERIES")
    lines.append("-" * 55)
    pending = pending_deliveries(deliveries)
    if pending:
        for d in pending:
            lines.append(f"  {format_delivery(d)}")
    else:
        lines.append("  None")

    lines.append("")
    lines.append("-" * 55)
    lines.append(f"DELIVERIES EXCEEDING {distance_threshold_km} KM")
    lines.append("-" * 55)
    long_haul = deliveries_exceeding_distance(deliveries, distance_threshold_km)
    if long_haul:
        for d in long_haul:
            lines.append(f"  {format_delivery(d)}")
    else:
        lines.append("  None")

    lines.append("=" * 55)
    return "\n".join(lines)


SAMPLE_DELIVERIES: list[dict] = [
    {"tracking_id": "TRK-1001", "destination": "Lagos", "distance_km": 24, "priority": 2, "status": "pending"},
    {"tracking_id": "TRK-1002", "destination": "Abuja", "distance_km": 78, "priority": 1, "status": "in_transit"},
    {"tracking_id": "TRK-1003", "destination": "Ibadan", "distance_km": 12, "priority": 3, "status": "pending"},
    {"tracking_id": "TRK-1004", "destination": "Kano", "distance_km": 145, "priority": 1, "status": "pending"},
    {"tracking_id": "TRK-1005", "destination": "Port Harcourt", "distance_km": 55, "priority": 2, "status": "delivered"},
    {"tracking_id": "TRK-1006", "destination": "Enugu", "distance_km": 8, "priority": 4, "status": "pending"},
    {"tracking_id": "TRK-1007", "destination": "Benin City", "distance_km": 63, "priority": 2, "status": "pending"},
]


if __name__ == "__main__":
    deliveries = load_deliveries(SAMPLE_DELIVERIES)
    index = build_tracking_index(deliveries)

    print(generate_delivery_report(deliveries, distance_threshold_km=50))

    found = search_by_tracking_id(index, "TRK-1004")
    print("\nLookup TRK-1004:", format_delivery(found) if found else "not found")
