"""Support-aware lower bounds on active S-boxes (manuscript Section 5.3, Table 4).

Byte-level MILP: binary x[k][p] marks byte p active at S-layer k. For the tier of
width n between layers k and k+1 and each block of n consecutive bytes, a binary
d marks the block active, with x <= d on both sides and
sum(x_in + x_out) >= (n + 1) d. The final round omits M32, so there are 4R - 1
tiers. By Proposition 2 the model is invariant under byte translations, which
act transitively, so byte 0 of the first layer is fixed active without loss of
generality (--no-fix drops this restriction).

Requires the optional solver:  pip install -r requirements-milp.txt
Run:  python -m mdhill.milp [ROUNDS ...] [--no-fix] [--check]
Output is CSV; --check asserts the values in the manuscript's Table 4.
"""
import sys
import time

TIERS = (4, 8, 16, 32)
EXPECTED = {1: 22, 2: 71, 3: 121, 4: 172, 6: 274, 8: 376, 12: 580}


def solve(rounds, time_limit=1800.0, fix_first_byte=True, tiers=TIERS):
    import highspy
    import numpy as np

    layers = 4 * rounds
    h = highspy.Highs()
    h.setOptionValue("output_flag", False)
    h.setOptionValue("time_limit", float(time_limit))
    inf = highspy.kHighsInf
    count = 0

    def var():
        nonlocal count
        h.addVar(0, 1)
        h.changeColIntegrality(count, highspy.HighsVarType.kInteger)
        count += 1
        return count - 1

    def row(lo, hi, cols, vals):
        h.addRow(lo, hi, len(cols), np.array(cols, dtype=np.int32), np.array(vals, dtype=float))

    x = [[var() for _ in range(32)] for _ in range(layers)]
    for k in range(layers - 1):
        n = tiers[k % 4]
        for start in range(0, 32, n):
            d = var()
            block = range(start, start + n)
            for p in block:
                row(-inf, 0, [x[k][p], d], [1, -1])
                row(-inf, 0, [x[k + 1][p], d], [1, -1])
            row(0, inf, [x[k][p] for p in block] + [x[k + 1][p] for p in block] + [d],
                [1] * (2 * n) + [-(n + 1)])
    if fix_first_byte:
        row(1, 1, [x[0][0]], [1])
    else:
        row(1, inf, x[0], [1] * 32)
    cost = np.zeros(count)
    for k in range(layers):
        for p in range(32):
            cost[x[k][p]] = 1
    h.changeColsCost(count, np.arange(count, dtype=np.int32), cost)
    started = time.perf_counter()
    h.run()
    elapsed = time.perf_counter() - started
    solution = h.getSolution().col_value
    info = h.getInfo()
    status = h.modelStatusToString(h.getModelStatus())
    profile = [round(sum(solution[x[k][p]] for p in range(32))) for k in range(layers)]
    return status, round(info.objective_function_value), round(info.mip_dual_bound), profile, elapsed


def main(argv):
    flags = {a for a in argv if a.startswith("--")}
    depths = [int(a) for a in argv if not a.startswith("--")] or sorted(EXPECTED)
    print("rounds,status,active_lower_bound,dual_bound,differential_weight,linear_weight,seconds,profile")
    for r in depths:
        status, bound, dual, profile, secs = solve(r, fix_first_byte="--no-fix" not in flags)
        layers = " | ".join(" ".join(map(str, profile[i:i + 4])) for i in range(0, len(profile), 4))
        print(f"{r},{status},{bound},{dual},{6 * bound},{3 * bound},{secs:.2f},{layers}")
        if "--check" in flags:
            assert status == "Optimal" and bound == dual, f"R={r}: not proven optimal"
            if r in EXPECTED:
                assert bound == EXPECTED[r], f"R={r}: {bound} != {EXPECTED[r]}"


if __name__ == "__main__":
    main(sys.argv[1:])
