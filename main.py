#!/usr/bin/env python3
# 0/1 Knapsack Blitz: Fastest Solver Wins
# Exact solver. Per case it picks the cheapest of capacity DP, value DP,
# and meet-in-the-middle (Pareto-pruned), based on estimated cost.
# I/O: reads every /input/<id>.in, writes /output/<id>.out
# (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override the directories).
# Revision: binary-splitting compression of identical items (capped at the
# count that can physically fit) plus slice-comprehension DP inner loops,
# replacing per-cell index loops; cuts both item count and per-cell cost.
import os
import sys
from bisect import bisect_right
from collections import Counter
from pathlib import Path


def _bundle(items, cap):
    """Compress identical items into O(log count) binary-split bundles.

    A bundle of k identical items is one 0/1 item of weight k*w, value k*v;
    chunks 1, 2, 4, ... represent every count up to the total. The count is
    first capped at cap // w, since more copies can never fit anyway, which
    also keeps every bundle weight within the capacity.
    """
    bundled = []
    append = bundled.append
    for (w, v), count in Counter(items).items():
        count = min(count, cap // w)
        k = 1
        while count:
            take = k if k < count else count
            append((w * take, v * take))
            count -= take
            k <<= 1
    return bundled


def solve_capacity(items, cap):
    """DP over capacities: dp[c] = best value at exact weight c (0-padded)."""
    dp = [0] * (cap + 1)
    reached = 0  # max weight reachable with the items processed so far
    # Lightest first: `reached` grows as slowly as possible, so early
    # slices stay short. The source slice is a snapshot of the previous
    # state, so each item is used at most once.
    for w, v in sorted(items):
        reached = min(cap, reached + w)
        dp[w:reached + 1] = [a if a >= b + v else b + v
                             for a, b in zip(dp[w:reached + 1],
                                             dp[:reached + 1 - w])]
    return max(dp)


def solve_value(items, cap, total_value):
    """DP over values: dp[x] = minimum weight achieving value x."""
    inf = cap + 1  # any weight above cap is infeasible; cap+1 is a sentinel
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    reached = 0  # max value reachable with the items processed so far
    for w, v in sorted(items, key=lambda item: item[1]):
        reached += v
        dp[v:reached + 1] = [a if a <= b + w else b + w
                             for a, b in zip(dp[v:reached + 1],
                                             dp[:reached + 1 - v])]
    for x in range(total_value, -1, -1):
        if dp[x] <= cap:
            return x
    return 0


def _subsets(items, cap):
    """All feasible (weight, value) subset sums of items."""
    subs = [(0, 0)]
    for w, v in items:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= cap]
    return subs


def solve_mitm(items, cap):
    """Meet-in-the-middle with a Pareto frontier on the second half."""
    half = len(items) // 2
    left = _subsets(items[:half], cap)
    right = _subsets(items[half:], cap)
    # Pareto-prune right: sort by weight asc (value desc for ties), keep
    # only entries whose value beats every lighter entry.
    right.sort(key=lambda p: (p[0], -p[1]))
    frontier_w = []
    frontier_v = []
    best_v = -1
    for w, v in right:
        if v > best_v:
            frontier_w.append(w)
            frontier_v.append(v)
            best_v = v
    best = 0
    for w, v in left:
        i = bisect_right(frontier_w, cap - w) - 1
        if i >= 0:
            total = v + frontier_v[i]
            if total > best:
                best = total
    return best


def solve_case(items, cap):
    # Drop items that can never help.
    items = [(w, v) for w, v in items if v > 0 and w <= cap]
    if not items:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= cap:
        return total_v
    # Compress repeats before costing: bundled items are exact for every
    # method below and can only shrink n and the value-DP table.
    items = _bundle(items, cap)
    n = len(items)
    total_v = sum(v for _, v in items)
    # Estimated costs; guard DP table sizes so a huge W / total value
    # never allocates an impossible table (the guaranteed bounds mean
    # at least one method is always cheap and feasible).
    cost_cap = n * cap if cap <= 4_000_000 else None
    cost_val = n * total_v if total_v <= 4_000_000 else None
    cost_mitm = (1 << ((n + 1) // 2)) * 4 if n <= 48 else None
    choices = []
    if cost_cap is not None:
        choices.append((cost_cap, 0))
    if cost_val is not None:
        choices.append((cost_val, 1))
    if cost_mitm is not None:
        choices.append((cost_mitm, 2))
    if not choices:  # Outside the stated bounds; MITM is the fallback.
        return solve_mitm(items, cap)
    method = min(choices)[1]
    if method == 0:
        return solve_capacity(items, cap)
    if method == 1:
        return solve_value(items, cap, total_v)
    return solve_mitm(items, cap)


def solve_text(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    pos = 0
    t = nums[pos]
    pos += 1
    out_lines = []
    for _ in range(t):
        if pos + 1 >= len(nums):
            break
        n = nums[pos]
        cap = nums[pos + 1]
        pos += 2
        items = []
        append = items.append
        for _ in range(n):
            append((nums[pos], nums[pos + 1]))
            pos += 2
        out_lines.append(str(solve_case(items, cap)))
    return "\n".join(out_lines) + ("\n" if out_lines else "")


def main():
    input_dir = Path(os.environ.get("MAKEFUN_INPUT_DIR", "/input"))
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    files = sorted(input_dir.glob("*.in")) if input_dir.is_dir() else []
    if not files:
        # No batch present: allow stdin -> stdout for manual runs.
        data = sys.stdin.buffer.read()
        if data.strip():
            sys.stdout.write(solve_text(data))
        return
    output_dir.mkdir(parents=True, exist_ok=True)
    for path in files:
        result = solve_text(path.read_bytes())
        (output_dir / (path.stem + ".out")).write_text(result)


if __name__ == "__main__":
    main()
