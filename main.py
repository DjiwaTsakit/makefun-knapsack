# 0/1 Knapsack Blitz — fastest exact solver.
#
# Reads a batch of cases from /input/<id>.in, writes one answer per case to
# /output/<id>.out. Every case meets at least one of four bounds, each with a
# fast exact method, so the solver picks the cheapest method per case:
#   (1) n x W <= 2,000,000        -> DP over capacities
#   (2) n x total value <= 2M     -> DP over values (min weight per value)
#   (3) n <= 30                   -> meet in the middle
#   (4) total usable weight <= W  -> take everything
# Before that it strips the free work: weight-0 items are pure profit, value-0
# items are dead weight, overweight items never fit, and dominated items
# (heavier and worth no more than a lighter one) can never be in an optimum.
# The pruning runs first because it shrinks n for every method below, and the
# all-fit check runs before any DP because it is O(n).
import os
from bisect import bisect_right


def solve_case(W, items):
    # items: list of (weight, value) as ints. Returns max total value.
    free = 0
    usable = []
    for w, v in items:
        if v <= 0:
            continue
        if w == 0:
            free += v
            continue
        if w > W:
            continue
        usable.append((w, v))
    if not usable:
        return free

    # All usable items fit: the answer is their total value.
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return free + total_v

    # No dominance pruning here: dropping a heavier item that a lighter item
    # "beats" is unsafe in 0/1 knapsack (both can be in the optimum, e.g.
    # (4,40) and (6,30) with W=10 score 70 together). The four methods below
    # are exact on the usable items as they are.
    n = len(usable)

    if n == 1:
        return free + usable[0][1]

    # Meet in the middle for small n.
    if n <= 30:
        return free + _meet_in_middle(W, usable)

    # Pick the cheaper DP. Recompute the value total after pruning.
    total_v = 0
    for _, v in usable:
        total_v += v
    cap_cost = n * W
    val_cost = n * total_v
    if cap_cost <= 2_000_000 and cap_cost <= val_cost:
        return free + _dp_capacity(W, usable)
    if val_cost <= 2_000_000:
        return free + _dp_value(W, usable, total_v)
    # No bound met (the rules say this never happens): fall back to the sparse
    # Pareto frontier, which is exact and never allocates a giant array.
    return free + _dp_sparse(W, usable)


def _dp_capacity(W, items):
    dp = [0] * (W + 1)
    for w, v in items:
        # Reversed scan keeps each item 0/1. Local binding keeps the loop hot.
        for cap in range(W, w - 1, -1):
            nv = dp[cap - w] + v
            if nv > dp[cap]:
                dp[cap] = nv
    return dp[W]


def _dp_value(W, items, total_v):
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        for val in range(total_v, v - 1, -1):
            nw = dp[val - v] + w
            if nw < dp[val]:
                dp[val] = nw
    # Largest value whose minimum weight fits.
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _meet_in_middle(W, items):
    half = len(items) // 2
    left = _subset_sums(items[:half], W)
    right = _subset_sums(items[half:], W)
    # right: weights ascending, values strictly increasing (Pareto).
    r_weights = [w for w, _ in right]
    r_values = [v for _, v in right]
    best = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect_right(r_weights, W - w) - 1
        if i >= 0:
            tot = v + r_values[i]
            if tot > best:
                best = tot
    return best


def _subset_sums(items, W):
    # All subset (weight, value) pairs, pruned to the Pareto frontier:
    # sorted by weight, values strictly increasing.
    sums = [(0, 0)]
    for w, v in items:
        sums += [(sw + w, sv + v) for sw, sv in sums if sw + w <= W]
        sums.sort()
        pruned = []
        best_v = -1
        for sw, sv in sums:
            if sv > best_v:
                best_v = sv
                pruned.append((sw, sv))
        sums = pruned
    return sums


def _dp_sparse(W, items):
    # Pareto frontier of (weight, value); exact, and fast when the frontier
    # stays small. Used only if no bound's DP fits.
    states = [(0, 0)]
    for w, v in items:
        merged = states + [(sw + w, sv + v) for sw, sv in states
                           if sw + w <= W]
        merged.sort()
        pruned = []
        best_v = -1
        for sw, sv in merged:
            if sv > best_v:
                best_v = sv
                pruned.append((sw, sv))
        states = pruned
    return states[-1][1] if states else 0


def main():
    # The harness mounts the case under /input and /output in a container; the
    # process driver instead passes the host directories in the environment.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    in_name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = list(map(int, f.read().split()))
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        n = next(it)
        W = next(it)
        items = [(next(it), next(it)) for _ in range(n)]
        out.append(str(solve_case(W, items)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = in_name[:-3] + ".out" if in_name.endswith(".in") else in_name + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
