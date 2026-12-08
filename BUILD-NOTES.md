# Build notes — 0/1 Knapsack Blitz (u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry: `main.py` — exact 0/1 knapsack solver, Python 3.13 stdlib only
(`os`, `bisect`). Reads `/input/<id>.in`, writes `/output/<id>.out`.
No network, no threads, no sleeping — CPU time is the score.

## Research (done before building)

Sources consulted: the kit's RULES.txt + competition.yaml (all four bounds,
hidden-test shapes, caps, 4–5x slower graders, startup counted); web
research on exact knapsack methods — classic DP over capacities and over
values (AtCoder-style min-weight DP), Horowitz–Sahni meet-in-the-middle
(1974), and sparse Pareto-frontier DP ("best pairs" list, built item by
item, as the kit's own reference program does). Compared on the actual
hidden shapes by benchmarking, not by theory alone.

## Approach chosen and why

Per case, after filtering to usable items (weight ≤ W) and dropping
zero-value items:

1. Total usable weight ≤ W → answer is the total value (O(n)).
2. n ≤ 30 → meet-in-the-middle. The frontier can explode on adversarial
   n ≤ 30 cases (value ≈ weight/1000 makes nearly every subset
   Pareto-optimal — measured: frontier past 262k pairs in 340 ms, still
   growing). MITM is deterministic: 2^15 subsets per half, ~70 ms local.
3. W ≤ 128 → classic DP over capacities, reversed loop (fastest when the
   table is tiny: N=20,000, W=60 measured 52 ms vs 285 ms frontier).
4. n ≥ 200 with tiny total value (≤ 2048, n·tv ≤ 2M) → DP over values
   (min-weight array). The hidden N=500, values 1..4 case: 59 ms vs 76 ms.
5. Otherwise → sparse Pareto-frontier DP: keep nondominated
   (weight, value) pairs, merge with the shifted frontier each item
   (`sorted()` on two sorted runs + one pruning pass). Beats a full n·W
   table by 2–15x on every large random shape (e.g. n=250, W=4000:
   4.6 ms vs 72 ms loop DP). Safety valve: if the frontier ever grows
   past 2048 pairs (near-proportional values), abort and restart with a
   plain DP over capacities or values — whichever bound holds.

Rejected: DP-over-capacity via list comprehensions / `map(max, …)` (slower
than the plain reversed loop in benchmarks); a two-pointer merge+prune
replacing `sorted()` (slower: 92 ms vs 76 ms on the N=500 case);
`itertools.accumulate` pruning (5x slower than the plain loop);
dominance pruning of items (unsafe: a dominated item can still belong to
an optimal set alongside its dominator).

## Local verification (Python 3.12, real /input → /output file I/O)

- `grade-local --driver docker`: unavailable (no docker on this machine);
  `--driver process`: needs `python3.13` on PATH, not installed. So the
  kit grader could not be run as-is; everything below was run by executing
  `main.py` per case with only that case's file mounted, exactly as the
  server does, and comparing against reference outputs / independent
  oracles (brute force, textbook loop DPs, branch-and-bound).
- Public examples: all 4 pass (ex1, ex2, ex3-edges, p1-practice).
- Fresh synthetic hidden-like suites (new seeds, never tuned to): 11/11
  pass — edge cases, 1,500 small random cases, 3× 15,000-item all-fit,
  all-fit with 5,000 too-heavy items, N=20,000 W=4000 (250 usable),
  40 mixed cases, adversarial MITM (value ≈ weight/1000, n=26/28/30),
  N=150 W=8000 (value ≈ weight+800), N=20,000 W=60, 20 cases
  N=80..120 W=500..800, 2 cases N=500 values 1..4.
- Adversarial value = weight cases (frontier worst case): correct via
  the abort→DP fallback (119 ms / 87 ms / 236 ms for the three shapes).
- Determinism: two runs of p1-practice byte-identical.

## Local timings (ms, incl. interpreter start, this machine)

| test | ms |
|---|---|
| ex1 / ex2 / ex3-edges | ~35 each |
| p1-practice (20 cases) | ~85 |
| edges (16 hand cases) | ~43 |
| 1,500 small random | ~49 |
| 3× 15,000 all-fit | ~70 |
| N=20,000 W=4000, 250 usable | ~53 |
| mixed 40 cases | ~48 |
| MITM adversarial n=26/28/30 | ~134 |
| N=150 W=8000 | ~74 |
| N=20,000 W=60 | ~107 |
| 20 cases N=80..120 | ~91 |
| 2× N=500 values 1..4 | ~159 |

Graders run ~4–5x slower than a fast laptop and count startup, so the
tightest hidden caps (1.5–1.6 s) still leave roughly 3–10x margin on
every shape above.

## Files

- `main.py` — the entry (only file the repo needs besides LICENSE).
- This file — build notes, not part of the graded program.

Final check before delivery: `python3 -m py_compile main.py` OK; entry
dir holds only `main.py` (5,753 bytes) and this file (4,402 bytes) — no
`.git`, no `__pycache__`, no secrets/keypairs/claim codes anywhere.
`main.py` was written and then revised twice in separate messages
(frontier abort→DP fallback, then the small-total-value DP dispatch),
per the authorship rule.
