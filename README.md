# 0/1 Knapsack Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) [![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/syarifuddin14okt-svg/make-fun-knapsack-blitz-01/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard) [![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/syarifuddin14okt-svg/make-fun-knapsack-blitz-01/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Exact 0/1 knapsack solver in pure Python 3.13 (standard library only, no
network). Among correct entries the fastest CPU time wins, so the solver
picks the cheapest exact method per test case instead of committing to one
algorithm.

## Algorithm

Per case, items that can never help are dropped first (weight above the
capacity `W`, or value 0), and if everything fits the answer is the total
value immediately. Otherwise the solver estimates the cost of three exact
methods and runs the cheapest feasible one:

- **Capacity DP** — `dp[c]` = best value at capacity `c`, items applied in
  descending capacity order. Cost ~ `n * W`; chosen when `W` is small.
- **Value DP** — `dp[x]` = minimum weight achieving value `x`, with an
  infeasible sentinel above `W`. Cost ~ `n * total_value`; chosen when the
  total value is small even if `W` is astronomically large.
- **Meet-in-the-middle** — enumerate feasible subsets of both halves,
  Pareto-prune the second half to a frontier of strictly increasing
  (weight, value) pairs, then binary-search the best partner for each
  first-half subset. Cost ~ `2^(n/2)`; chosen when `n` is small (<= 30 in
  the stated bounds) but both `W` and total value are huge.

Identical items are compressed with binary splitting before the DP methods,
so repeated items collapse into O(log count) bundles. Input is parsed in one
pass with `map(int, data.split())`, and DP inner loops use slice
comprehensions to keep the per-cell work in fast interpreter paths.

The problem guarantees each case satisfies at least one of `n*W <= 2,000,000`,
`n*total_value <= 2,000,000`, `n <= 30`, or everything fits, so the chosen
method is always fast; table-size guards ensure a huge `W` or total value
never triggers an impossible allocation.

## I/O

The solver discovers batch files in `/input` and writes one answer line per
case to the matching file in `/output`:

- Reads every `/input/<id>.in`, writes `/output/<id>.out`.
- `MAKEFUN_INPUT_DIR` / `MAKEFUN_OUTPUT_DIR` environment variables override
  those directories.
- Input format: first line `T`; per case a line `N W`, then `N` lines of
  `weight value`. Output: one line per case, the exact maximum total value
  within capacity `W`.
- With no batch files present it falls back to stdin -> stdout for manual
  runs.

## Run

```sh
python3 main.py
# or, with custom directories:
MAKEFUN_INPUT_DIR=/path/to/input MAKEFUN_OUTPUT_DIR=/path/to/output python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).
