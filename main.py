"""Exact shortest-path answers for one directed graph case.

Reads the single case file in /input and writes answers to the matching
file in /output (falling back to stdin/stdout when /input is absent).
Queries are grouped by source so each distinct source costs one search,
and a search stops as soon as every target asked from that source is
settled. Edge weights are non-negative integers of any size; answers are
exact Python integers.
"""

from heapq import heappop, heappush
from os import _exit, listdir, write
from sys import argv, stdin

from _json import make_scanner


class _ScanContext:
    """Minimal context the C JSON scanner needs to decode a list of ints."""

    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = float
    strict = True
    memo = {}


_scan = make_scanner(_ScanContext())
_TO_COMMA = {32: 44, 10: 44}  # space and LF both become a comma


def _parse(data):
    """Decode every integer in the case.

    The graded format separates numbers with one space and ends lines
    with LF, so translating that whitespace to commas turns the case
    into a JSON array the C scanner decodes in one pass. Anything
    irregular (CRLF, tabs, repeated spaces) makes the scanner raise,
    and the plain split-based parse handles it instead.
    """
    try:
        return _scan("[" + data.decode().strip().translate(_TO_COMMA) + "]", 0)[0]
    except Exception:
        return list(map(int, data.split()))


def _solve(data):
    nums = _parse(data)
    if len(nums) < 3:
        return b""
    n, m, q = nums[0], nums[1], nums[2]

    # Pack each edge into one int, (weight << shift) | target. Targets
    # fit below 2**shift, so unpacking is a mask and a shift, and the
    # weight keeps every bit however large it is.
    shift = max(15, (n + 1).bit_length())
    mask = (1 << shift) - 1
    adj = [[] for _ in range(n + 1)]
    maxw = 0
    edges = iter(nums[3:3 + 3 * m])
    for u, v, w in zip(edges, edges, edges):
        adj[u].append((w << shift) | v)
        if w > maxw:
            maxw = w

    # Group query indices by source, then by target: repeated pairs and
    # repeated sources are answered by a single search. Answers are
    # kept as strings so each distinct answer is converted once, however
    # many queries repeat it.
    parts = ["-1"] * q
    groups = {}
    groups_get = groups.get
    queries = iter(nums[3 + 3 * m:3 + 3 * m + 2 * q])
    qi = 0
    for s, t in zip(queries, queries):
        if s == t:
            parts[qi] = "0"
        else:
            group = groups_get(s)
            if group is None:
                groups[s] = {t: [qi]}
            else:
                slot = group.get(t)
                if slot is None:
                    group[t] = [qi]
                else:
                    slot.append(qi)
        qi += 1

    if m and groups:
        # Timestamped distances: one pair of arrays reused for every
        # source, so many-source cases never pay to clear N entries.
        dist = [0] * (n + 1)
        stamp = [0] * (n + 1)
        tstamp = [0] * (n + 1)
        mark = 0
        dial = maxw <= 64
        push = heappush
        pop = heappop
        for s, targets in groups.items():
            mark += 1
            dist[s] = 0
            stamp[s] = mark
            for t in targets:
                tstamp[t] = mark
            remaining = len(targets)
            if dial:
                # Circular Dial buckets: live queued distances always
                # lie within maxw of the distance being settled, so a
                # ring wider than maxw never mixes two live distances
                # in one slot. A heap of live bucket distances jumps
                # over empty stretches instead of scanning them.
                size = 128
                ring = [[] for _ in range(size)]
                tags = [-1] * size
                ring[0].append(s)
                tags[0] = 0
                heap = [0]
                while heap:
                    d = pop(heap)
                    slot = d & (size - 1)
                    if tags[slot] != d:
                        continue
                    # Iterating the bucket list also visits nodes a
                    # zero-weight edge appends to it during the drain.
                    for u in ring[slot]:
                        if stamp[u] != mark or dist[u] != d:
                            continue
                        if tstamp[u] == mark:
                            remaining -= 1
                            if not remaining:
                                break
                        for e in adj[u]:
                            v = e & mask
                            nd = d + (e >> shift)
                            if stamp[v] != mark or nd < dist[v]:
                                stamp[v] = mark
                                dist[v] = nd
                                nslot = nd & (size - 1)
                                if tags[nslot] != nd:
                                    tags[nslot] = nd
                                    ring[nslot] = [v]
                                    push(heap, nd)
                                else:
                                    ring[nslot].append(v)
                    if not remaining:
                        break
            else:
                # Bucket Dijkstra: nodes wait in a dict bucket keyed by
                # their tentative distance, and the heap holds only
                # live bucket distances, not one entry per relaxation.
                buckets = {0: [s]}
                buckets_get = buckets.get
                heap = [0]
                while heap:
                    d = pop(heap)
                    bucket = buckets_get(d)
                    if bucket is None:
                        continue
                    for u in bucket:
                        if stamp[u] != mark or dist[u] != d:
                            continue
                        if tstamp[u] == mark:
                            remaining -= 1
                            if not remaining:
                                break
                        for e in adj[u]:
                            v = e & mask
                            nd = d + (e >> shift)
                            if stamp[v] != mark or nd < dist[v]:
                                stamp[v] = mark
                                dist[v] = nd
                                waiting = buckets_get(nd)
                                if waiting is None:
                                    buckets[nd] = [v]
                                    push(heap, nd)
                                else:
                                    waiting.append(v)
                    # The drained bucket stays in the dict: no later
                    # relaxation can land on a distance that has already
                    # been settled, so it is never refilled.
                    if not remaining:
                        break
            for t, idxs in targets.items():
                if stamp[t] == mark:
                    a = str(dist[t])
                    for i in idxs:
                        parts[i] = a

    return ("\n".join(parts) + "\n").encode() if q else b""


def main():
    try:
        names = listdir("/input")
    except OSError:
        names = None
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as f:
            data = f.read()
        stem = name[:-3] if name.endswith(".in") else name
        out = _solve(data)
        with open("/output/" + stem + ".out", "wb") as f:
            f.write(out)
    elif len(argv) > 2:
        with open(argv[1], "rb") as f:
            data = f.read()
        out = _solve(data)
        with open(argv[2], "wb") as f:
            f.write(out)
    else:
        write(1, _solve(stdin.buffer.read()))
    _exit(0)


if __name__ == "__main__":
    main()
