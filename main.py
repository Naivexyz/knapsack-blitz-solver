"""Exact 0/1 knapsack solver (Python 3.13, standard library only).

Reads one test batch from /input/<id>.in and writes one answer per case
to /output/<id>.out (file I/O replaces stdin/stdout for this bounty).

Per case the solver picks the cheapest exact method the case's bounds
allow: weight DP, value DP, meet-in-the-middle, or the trivial sum when
every usable item fits.  Every answer is the exact optimal integer.
"""

import os
import sys
from bisect import bisect_right

INF = 1 << 62


def dp_weight(items, W):
    """0/1 DP over capacity.  Cost ~ n * W cell updates."""
    dp = [0] * (W + 1)
    d = dp
    for wi, vi in items:
        # Reverse scan keeps each item usable at most once.
        for c in range(W, wi - 1, -1):
            nv = d[c - wi] + vi
            if nv > d[c]:
                d[c] = nv
    return d[W]


def dp_value(items, W, vtot):
    """0/1 DP over total value: dp[v] = min weight reaching value v."""
    dp = [INF] * (vtot + 1)
    dp[0] = 0
    d = dp
    vmax = 0
    for wi, vi in items:
        for v in range(vmax, -1, -1):
            nw = d[v] + wi
            if nw < d[v + vi]:
                d[v + vi] = nw
        vmax += vi
    for v in range(vmax, -1, -1):
        if d[v] <= W:
            return v
    return 0


def _pareto(items, W):
    """Pareto-optimal (weight, value) subset sums, weight ascending,
    value strictly increasing."""
    sums = [(0, 0)]
    for wi, vi in items:
        sums += [(w + wi, v + vi) for w, v in sums if w + wi <= W]
    # Plain tuple sort: C-level comparisons, faster than a key function.
    # Equal weights keep the smaller value first; the prune below may
    # keep both, which is harmless (the smaller one never wins a query).
    sums.sort()
    out = []
    best = -1
    for w, v in sums:
        if v > best:
            out.append((w, v))
            best = v
    return out


def mitm(items, W):
    """Meet in the middle.  Cost ~ 2 ** (n / 2)."""
    h = len(items) // 2
    left = _pareto(items[:h], W)
    right = _pareto(items[h:], W)
    rw = [w for w, _v in right]
    rv = [v for _w, v in right]
    best = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            s = v + rv[i]
            if s > best:
                best = s
    return best


def dp_frontier(items, W):
    """Pareto-frontier DP.  Fallback for cases where no DP bound or
    meet-in-the-middle applies (the rules guarantee this never happens,
    but correctness must not depend on that)."""
    pairs = [(0, 0)]
    for wi, vi in items:
        cand = [(w + wi, v + vi) for w, v in pairs if w + wi <= W]
        merged = sorted(pairs + cand)
        out = []
        best = -1
        for w, v in merged:
            if v > best:
                out.append((w, v))
                best = v
        pairs = out
    return pairs[-1][1] if pairs else 0


def solve_case(items, W):
    """items: list of (weight, value) with weight <= W and value > 0."""
    if not items:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    n = len(items)
    cost_w = n * W if n * W <= 2000000 else None
    cost_v = n * total_v if n * total_v <= 2000000 else None
    cost_m = (1 << (n // 2)) if n <= 32 else None
    # Pick the cheapest applicable exact method.
    best_cost = None
    best_fn = None
    if cost_w is not None:
        best_cost, best_fn = cost_w, 0
    if cost_v is not None and (best_cost is None or cost_v < best_cost):
        best_cost, best_fn = cost_v, 1
    if cost_m is not None:
        # MITM does ~8 cheap ops per subset; weight it accordingly.
        cm = cost_m * 8
        if best_cost is None or cm < best_cost:
            best_cost, best_fn = cm, 2
    if best_fn == 0:
        return dp_weight(items, W)
    if best_fn == 1:
        return dp_value(items, W, total_v)
    if best_fn == 2:
        return mitm(items, W)
    return dp_frontier(items, W)


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    p = 1
    out = []
    for _ in range(t):
        n = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        for _i in range(n):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v > 0:
                items.append((w, v))
        out.append(str(solve_case(items, W)))
    return "\n".join(out) + "\n"


def main():
    if len(sys.argv) >= 3:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        in_dir = "/input"
        out_dir = "/output"
        names = [nm for nm in os.listdir(in_dir) if nm.endswith(".in")]
        names.sort()
        in_path = os.path.join(in_dir, names[0])
        stem = names[0][:-3]
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, stem + ".out")
    with open(in_path, "rb") as f:
        data = f.read()
    result = solve(data)
    with open(out_path, "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
