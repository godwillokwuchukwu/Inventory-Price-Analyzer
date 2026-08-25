# Algorithm Notes

Complexity reference for the algorithms used across the Inventory Price
Analyzer and Delivery Priority Analyzer. `n` is the number of items in
the collection being processed.

## Linear search — `search_product()`, list-based lookups

Checks items one at a time until a match is found or the list is
exhausted.

- **Best case:** O(1) — match is the first item
- **Worst case:** O(n) — match is last, or absent entirely
- Used for name search across the inventory, since names support
  partial/substring matching, which a plain dict key can't do directly.

## Dict lookup — `search_by_tracking_id()`

Backed by a prebuilt `tracking_id -> delivery` dict
(`build_tracking_index()`).

- **Average case:** O(1) per lookup
- **Build cost:** O(n) once, up front
- Worth the O(n) index-build cost when many repeated exact lookups are
  expected — which is the normal access pattern for tracking IDs (a
  unique key with mostly exact-match queries), unlike free-text product
  name search.

## `min()` / `max()` with `key=`

- **Complexity:** O(n) — one pass over the collection
- Deliberately used instead of sorting the whole collection just to
  read off one endpoint. Sorting the whole list to find a single min or
  max is wasted work: sorting costs O(n log n) but the answer only ever
  needed O(n).

## `sorted()` vs `list.sort()`

- `sorted(iterable)` returns a **new** list; the original is untouched.
  Used throughout both analyzers so the base inventory/delivery list
  stays in its original (e.g. insertion) order and can be re-sorted by
  a different key later without re-loading data.
- `list.sort()` sorts **in place** and returns `None`. Better when you
  own the list, don't need the original order, and want to avoid the
  memory overhead of a second list.
- Both use Python's Timsort under the hood: **O(n log n)** worst case,
  **O(n)** best case on already (or nearly) sorted input, because
  Timsort detects and reuses existing "runs" of ordered data instead of
  re-sorting them from scratch.

## `heapq.nsmallest()` — `top_priority_deliveries()`

- **Complexity:** O(n + k log n) for the top *k* items, versus O(n log n)
  for a full sort.
- Chosen because the delivery report only ever needs the top few
  highest-priority deliveries, not a fully ordered list — the smaller
  `k` is relative to `n`, the bigger the win over sorting everything.

## Filtering (out-of-stock, pending, over-threshold)

- **Complexity:** O(n) — every filter is a single pass with a
  predicate (`stock == 0`, `status == "pending"`, `distance > threshold`).
- No sorting is required for filtering; sorting a list purely to filter
  it is another common case of doing O(n log n) work for an O(n) job.

## When a list stops being enough

A list is the right structure while the dominant operations are
*sequential*: scan everything, filter, sort, aggregate. The moment
**repeated exact-key lookups** become the dominant operation on a
large, frequently-queried dataset, a list's O(n) lookup cost starts to
show — that's the signal to move to:

- A **dict** keyed by the lookup field (as `delivery_priority_analyzer`
  already does for `tracking_id`), for O(1) average-case lookups in
  memory, or
- A **database with an index** on that field, once the data no longer
  comfortably fits in memory or needs to be queried by multiple
  services concurrently.

## Binary search (not currently used, but relevant)

Binary search repeatedly halves a *sorted* search space.

- **Complexity:** O(log n)
- Requires the collection to already be sorted by the search key —
  the sort itself costs O(n log n), so binary search only pays off
  when the same sorted collection is searched **many** times, amortizing
  that one-time sort cost. `bisect` is the standard library's tool for
  this once data is kept sorted.
