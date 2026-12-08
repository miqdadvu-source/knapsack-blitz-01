# 0/1 Knapsack Blitz — fastest exact solver

![bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)
![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/miqdadvu-source/knapsack-blitz-01/rank.svg)
![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/miqdadvu-source/knapsack-blitz-01/reward.svg)

Exact 0/1 knapsack solver in pure Python 3.13 stdlib, built for the
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
bounty on make.fun. One `main.py`, no network, no files outside the repo,
deterministic: the same input always yields the same answers.

## Method

Per test case the solver picks the cheapest exact method for the case's
shape (the rules guarantee every case meets at least one bound):

- **All fit** — total usable weight ≤ W: answer is the sum of values.
- **Capacity DP** (n×W ≤ 2,000,000) — reverse-loop DP; a slice-comprehension
  loop is used for wide capacities (W ≥ 400), an explicit loop for narrow ones.
- **Value DP** (n×total-value ≤ 2,000,000) — min-weight-for-value DP, same
  wide/narrow loop choice.
- **Meet in the middle** (n ≤ 30) — Pareto frontier of each half plus a
  two-pointer merge; the frontier is tiny on random data.
- **Pareto frontier** fallback — never needed under the stated bounds.
- **Weight-class top-k pruning** — when not all items fit, for each weight w
  only the ⌊W/w⌋ highest-value items can appear in an optimum.

Fast single-pass integer parsing; answers are written once, joined.

## Local verification

- All 4 public examples pass (ex1-brief, ex2-brief, ex3-edges, p1-practice).
- 10 generated hidden-like suites (edge cases, 1,500 small random, all-fit
  15,000-item, N=20,000 W=4,000, mixed 40-case, MITM N=26/28/30, correlated
  N=150 W=8,000, N=20,000 W=60, 20-case N=80–120, N=500 values 1–4) all
  pass against an independent oracle.
- Total solve time across the 10 suites: ~340 ms on this machine
  (excluding interpreter startup and parsing).
