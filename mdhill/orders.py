"""Activity bounds for all 24 orders of the four tiers (manuscript Section 5.5, Table 6).

For each order of (4, 8, 16, 32) within a round, prints the count-only bound of
Theorem 2 for 2 and 4 rounds and the support-aware MILP bound for 2, 4 and 12
rounds. The terminal round omits its last tier in each case. Every order costs
1920 field multiplications per round.

Requires the optional solver:  pip install -r requirements-milp.txt
Run:  python -m mdhill.orders [--check]
"""
import sys
from itertools import permutations

from .milp import solve

PAPER = (4, 8, 16, 32)
EXPECTED_PAPER = {2: 71, 4: 172, 12: 580}
EXPECTED_RANGE_R4 = (165, 234)


def count_only(rounds, tiers):
    thresholds = ([n + 1 for n in tiers] * rounds)[:4 * rounds - 1]
    costs = {v: v for v in range(1, 33)}
    for b in thresholds:
        costs = {v: v + min(costs[u] for u in range(1, 33) if u + v >= b) for v in range(1, 33)}
    return min(costs.values())


def main(argv):
    check = "--check" in argv
    rows = []
    for tiers in permutations(PAPER):
        milp = {}
        for r in (2, 4, 12):
            status, bound, dual, _, _ = solve(r, tiers=tiers)
            if check:
                assert status == "Optimal" and bound == dual, (tiers, r)
            milp[r] = bound
        rows.append((tiers, count_only(2, tiers), count_only(4, tiers), milp[2], milp[4], milp[12]))
    rows.sort(key=lambda row: (row[4], row[3], row[0]))
    print("order,relaxation_R2,relaxation_R4,milp_R2,milp_R4,milp_R12")
    for tiers, *values in rows:
        print("-".join(map(str, tiers)) + "," + ",".join(map(str, values)) + (",paper" if tiers == PAPER else ""))
    if check:
        paper = next(row for row in rows if row[0] == PAPER)
        assert (paper[3], paper[4], paper[5]) == tuple(EXPECTED_PAPER[r] for r in (2, 4, 12))
        assert (min(row[4] for row in rows), max(row[4] for row in rows)) == EXPECTED_RANGE_R4
        assert sum(1 for row in rows if row[4] < paper[4]) == 6


if __name__ == "__main__":
    main(sys.argv[1:])
