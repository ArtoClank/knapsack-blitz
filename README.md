# 0/1 Knapsack Blitz — exact solver

[![make.fun](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ArtoClank/knapsack-blitz/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/ArtoClank/knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in Python 3.13 (standard library only) for the [0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) bounty on [make.fun](https://make.fun). It reads a batch of cases from `/input/<id>.in` and writes one answer per case to `/output/<id>.out`.

## Method

Per case, after filtering to usable items (weight ≤ W) and dropping zero-value items, the solver picks the fastest exact method for the bound that case meets:

- **Everything fits** → the answer is the total value.
- **n ≤ 30** → Horowitz–Sahni meet in the middle (deterministic 2^(n/2)).
- **W ≤ 128** → classic DP over capacities, reversed loop.
- **n ≥ 200 with tiny total value** → DP over values (min-weight array).
- **Otherwise** → sparse Pareto-frontier DP ("best pairs"), with a safety valve: if the frontier ever passes 2,048 pairs it aborts and restarts with a plain DP over capacities or values, whichever bound holds.

Every answer is the exact optimum; no heuristics, no approximations, no network, no threads, no sleeping — CPU time is the score.

## Local verification

All 4 public examples pass, plus 11 fresh synthetic hidden-like suites against independent oracles (brute force, textbook DPs, branch-and-bound), and two runs are byte-identical. Worst hidden-like shape locally is ~159 ms (2× N=500, values 1–4) against 1.5–1.6 s caps — see [BUILD-NOTES.md](BUILD-NOTES.md) for the full research notes, approach, and timings.

## Run locally

Grade with the kit's own grader (process driver; no Docker needed):

```sh
node cli/makefun.mjs grade-local --kit <kit dir> --bot <this repo> --driver process
```

Or run one case by hand: copy `<id>.in` into `/input/` as the only file, run `python3 main.py`, and compare `/output/<id>.out` with the reference.

## Layout

- `main.py` — the entrypoint (the only file the grader runs).
- `BUILD-NOTES.md` — research notes: what was learned, which approach was chosen and why, and the local grade numbers.

## License

MIT — see [LICENSE](LICENSE).
