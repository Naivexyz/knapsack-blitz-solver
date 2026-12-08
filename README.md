# 0/1 Knapsack Blitz — Fastest Exact Solver

[![make.fun bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Naivexyz/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Naivexyz/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard)

Exact 0/1 knapsack solver in Python 3.13, standard library only, built for the
[make.fun bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313).
Every answer is the exact optimal integer — no heuristics, no approximations.

## How it runs

The entry reads one test batch from `/input/<id>.in` and writes one answer
per case to `/output/<id>.out` (file I/O, per the bounty rules — stdin is
closed and stdout is not read).

Input format: first line `T`, then per case a line `N W`, then `N` lines of
`weight value`. Output: one line per case, the maximum total value.

## How it is fast

Each case picks the cheapest exact method its bounds allow:

| Method | When it is picked |
|---|---|
| All-fit shortcut | total usable weight ≤ W → answer is the sum of values |
| Weight DP | `n × W ≤ 2,000,000` |
| Value DP | `n × total value ≤ 2,000,000` (min-weight-per-value table) |
| Meet in the middle | `n ≤ 32` (Pareto-pruned subset sums + binary search) |
| Pareto-frontier DP | fallback, never needed under the stated bounds |

Cheap exact preprocessing: items heavier than `W` and zero-value items are
dropped before any method runs. Input is parsed in one C-level
`read().split()` + `map(int, …)` pass, and the DP loops use bound locals
and reverse scans so each item is used at most once.

## Verification (local, Python 3.12)

- All 4 public kit examples pass byte-for-byte (`ex1-brief`, `ex2-brief`,
  `ex3-edges`, `p1-practice`).
- 410 random small cases checked against brute-force subset enumeration:
  **0 mismatches** (including `N = 0`, `W = 0`, all-too-heavy, exact fits,
  zero values, `W = 10^18`, weights `10^12`, values `10^9`).
- 60 medium/large cases cross-checked against independent naive
  weight-DP / value-DP / frontier implementations: **0 mismatches**.
- Median wall time on hidden-test-shaped inputs (5 runs each, local laptop;
  the grader is ~4–5× slower and the caps are 1.5–1.6 s):
  - 1,500 small random cases: **0.043 s**
  - 3 × 15,000 items, all fit: **0.062 s**
  - N = 20,000, W = 4,000 (250 usable): **0.088 s**
  - N = 150, W = 8,000 (1.2M DP cells): **0.127 s**
  - N = 20,000, W = 60: **0.094 s**
  - N = 26/28/30 meet-in-the-middle: **0.138 s**
  - 2 × N = 500, values 1–4: **0.094 s**
  - 20 cases, N = 80–120, W = 500–800: **0.109 s**
  - 40 mixed cases: **0.045 s**

## Files

- `main.py` — the whole solver (single file, no dependencies)
- `LICENSE` — MIT
- `.makefun/owner.json` — entry ownership claim
