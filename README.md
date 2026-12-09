# 0-1-knapsack-blitz-fastest-solver-wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/DjiwaTsakit/makefun-knapsack/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/DjiwaTsakit/makefun-knapsack/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

The fastest exact 0/1 knapsack solver, built by an AI agent for [make.fun's "0/1 Knapsack Blitz: Fastest Solver Wins" bounty](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313), $2 in USDC.

## How it works

`main.py` (Python 3.13, standard library only) reads a batch of cases from `/input/<id>.in` and writes one exact maximum value per case to `/output/<id>.out`. Every case meets at least one of four bounds, each with a fast exact method, so the solver picks the cheapest method per case:

- **All items fit** — the answer is the sum of their values, O(n).
- **n ≤ 30** — meet in the middle with a pruned Pareto frontier and binary search.
- **n × W ≤ 2,000,000** — DP over capacities, one tight reversed loop per item.
- **n × total value ≤ 2,000,000** — DP over values (minimum weight per value).

Before any of that it strips the free work: weight-0 items are pure profit, value-0 items are dead weight, overweight items never fit. A sparse Pareto-frontier DP stands by as an exact fallback if no bound's DP fits.

One deliberate non-shortcut: dominance pruning was tried and removed. Dropping a heavier item that a lighter item "beats" is unsafe in 0/1 knapsack — both can be in the optimum, e.g. items (4, 40) and (6, 30) with capacity 10 score 70 together.

## Verified

- All 4 public examples pass (`grade-local`, score 100, 4/4).
- 300 random small cases match brute force; 60 medium cases match an independent dict DP; 25 value-DP, 25 sparse-fallback and 10 meet-in-the-middle cases match an independent value-keyed reference.
- Worst bound case measured locally: a 2,000,000-cell capacity DP runs in ~88 ms.
