"""0/1 Knapsack Blitz -- exact solver, Python 3.13 stdlib only.

Reads the batch from /input/<id>.in, writes one answer per case to
/output/<id>.out (stdin is closed and stdout is not read in grading).

Method, chosen per case after filtering to usable items (weight <= W)
and dropping zero-value items:
  * everything fits            -> sum of values
  * n <= 30                     -> meet in the middle (Horowitz-Sahni);
                                 the Pareto frontier can explode on
                                 adversarial n<=30 cases (value ~ weight),
                                 MITM is deterministic 2^(n/2)
  * W <= 128                    -> classic DP over capacities, reversed loop
  * otherwise                   -> sparse Pareto-frontier DP ("best pairs"):
                                 keep the nondominated (weight, value) pairs,
                                 merge with the shifted frontier each item.
                                 Frontier size is bounded by min(W, total
                                 value)+1 and stays small on random data, so
                                 it beats a full n*W table on every large
                                 hidden shape except tiny W (handled above).
                                 Safety valve: if the frontier ever grows
                                 past 2048 pairs (near-proportional values
                                 make almost every subset Pareto-optimal),
                                 abort and restart with a plain DP over
                                 capacities (n*W <= 2,000,000) or over
                                 values (n*total value <= 2,000,000) --
                                 one of the two always holds for cases that
                                 reach this point, by the four bounds.
  * small total value, many items -> DP over values directly (n*total value
                                 <= 2,000,000, total value <= 2048): when
                                 values are tiny the frontier's per-item
                                 overhead beats the plain value DP, so this
                                 runs before the frontier for n >= 200.
"""

import os
from bisect import bisect_right

_FRONTIER_LIMIT = 2048


def _dp_cap(items, W):
    dp = [0] * (W + 1)
    for w, v in items:
        for c in range(W, w - 1, -1):
            nv = dp[c - w] + v
            if nv > dp[c]:
                dp[c] = nv
    return dp[W]


def _dp_val(items, W, totv):
    INF = 10 ** 30
    dp = [INF] * (totv + 1)
    dp[0] = 0
    for w, v in items:
        for x in range(totv, v - 1, -1):
            nw = dp[x - v] + w
            if nw < dp[x]:
                dp[x] = nw
    for x in range(totv, -1, -1):
        if dp[x] <= W:
            return x
    return 0


def _frontier(items, W, limit=_FRONTIER_LIMIT):
    f = [(0, 0)]
    for w, v in items:
        lim = W - w
        cand = [(a + w, b + v) for a, b in f if a <= lim]
        if not cand:
            continue
        m = sorted(f + cand)
        nf = []
        best = -1
        last_w = -1
        for a, b in m:
            if b > best:
                if a == last_w:
                    nf[-1] = (a, b)
                else:
                    nf.append((a, b))
                    last_w = a
                best = b
        f = nf
        if len(f) > limit:
            return -1
    return f[-1][1]


def _mitm(items, W):
    n = len(items)
    h = n // 2

    def subsets(part):
        out = [(0, 0)]
        for w, v in part:
            out += [(a + w, b + v) for a, b in out if a + w <= W]
        return out

    left = subsets(items[:h])
    right = subsets(items[h:])
    right.sort()
    rw = []
    rv = []
    best = -1
    for a, b in right:
        if b > best:
            rw.append(a)
            rv.append(b)
            best = b
    ans = 0
    for a, b in left:
        if a <= W:
            k = bisect_right(rw, W - a) - 1
            if k >= 0 and b + rv[k] > ans:
                ans = b + rv[k]
    return ans


def solve_case(items, W):
    n = len(items)
    if n == 0 or W == 0:
        return 0
    tw = 0
    tv = 0
    for w, v in items:
        tw += w
        tv += v
    if tw <= W:
        return tv
    if n <= 30:
        return _mitm(items, W)
    if W <= 128:
        return _dp_cap(items, W)
    if n >= 200 and tv <= 2048 and n * tv <= 2000000:
        return _dp_val(items, W, tv)
    ans = _frontier(items, W)
    if ans >= 0:
        return ans
    # Frontier blew up: fall back to a plain DP under whichever bound holds.
    if n * W <= 2000000:
        return _dp_cap(items, W)
    if n * tv <= 2000000:
        return _dp_val(items, W, tv)
    return _frontier(items, W, limit=1 << 62)


def main():
    try:
        names = os.listdir("/input")
        in_path = "/input/" + names[0]
        out_id = names[0][:-3] if names[0].endswith(".in") else names[0]
        data = open(in_path, "rb").read().split()
    except OSError:
        import sys
        data = sys.stdin.buffer.read().split()
        out_id = None
    nums = list(map(int, data))
    t = nums[0]
    i = 1
    out = []
    for _ in range(t):
        n = nums[i]
        W = nums[i + 1]
        i += 2
        items = []
        for _ in range(n):
            w = nums[i]
            v = nums[i + 1]
            i += 2
            if w <= W and v:
                items.append((w, v))
        out.append(str(solve_case(items, W)))
    text = "\n".join(out) + "\n"
    if out_id is None:
        import sys
        sys.stdout.write(text)
    else:
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + out_id + ".out", "w") as fh:
            fh.write(text)


if __name__ == "__main__":
    main()
