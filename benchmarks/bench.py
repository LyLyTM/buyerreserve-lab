"""Benchmarks for buyerreserve-lab (exact Fraction arithmetic).

Reserve candidates are the grid {0, 1/20, ..., 1} plus seller cost
points unless stated; guarantees over a restricted candidate set are
achievable lower bounds on the true sup over all (randomised) reserves.
inf over buyer values is exact (critical values, both sides).
"""
import itertools
import random
import statistics
import time
from fractions import Fraction as F

from buyerreserve.core import (
    allowed_set_guarantee, check_seller, deterministic_guarantee,
    equal_revenue_seller01, fixed_price_guarantee, inf_ratio,
    mixture_ratio, opt_welfare, oracle_reserve, randomised_guarantee,
    reserve_dist_inf_ratio, welfare,
)

GRID20 = [F(i, 20) for i in range(21)]
GRID10 = [F(i, 10) for i in range(11)]
WORST3 = check_seller([(F(0), F(3, 5)), (F(1, 2), F(1, 10)), (F(1), F(3, 10))])


def cands(seller, grid=GRID20):
    return sorted(set(grid) | {c for c, _ in seller})


def summary(seller, grid=GRID20):
    cs = cands(seller, grid)
    det = deterministic_guarantee(seller, cs)
    rnd, support = randomised_guarantee(seller, cs)
    fixed = fixed_price_guarantee(seller)
    nores = inf_ratio(seller, F(0))[0]
    return det, rnd, support, fixed, nores


def table1_families():
    print("== 1. Families: deterministic vs randomised reserve, fixed price, no reserve ==")
    rows = []
    for k in range(1, 7):
        rows.append((f"equal-revenue[0,1] k={k}", equal_revenue_seller01(k)))
    for n in (2, 3, 4, 8):
        rows.append((f"uniform[0,1) n={n}",
                     check_seller([(F(i, n), F(1, n)) for i in range(n)])))
    for p in (F(1, 4), F(1, 2), F(3, 4)):
        rows.append((f"two-point 0/1 p0={p}",
                     check_seller([(F(0), p), (F(1), 1 - p)])))
    rows.append(("worst 3-point census", WORST3))
    for name, seller in rows:
        det, rnd, support, fixed, nores = summary(seller)
        print(f"{name:28s} det={float(det[0]):.4f} (r={float(det[1]):.2f}) "
              f"rnd={float(rnd):.4f} (|supp|={len(support)}) "
              f"fixed={float(fixed[0]):.4f} nores={float(nores):.4f}")


def census(sellers, grid=GRID10):
    out = []
    for seller in sellers:
        cs = cands(seller, grid)
        det = deterministic_guarantee(seller, cs)[0]
        rnd = randomised_guarantee(seller, cs)[0]
        fixed = fixed_price_guarantee(seller)[0]
        out.append((seller, det, rnd, fixed))
    return out


def report_census(label, rows):
    for idx, name in ((1, "det"), (2, "rnd"), (3, "fixed")):
        vals = [float(r[idx]) for r in rows]
        worst = min(rows, key=lambda r: r[idx])
        print(f"{label} {name:5s} min={min(vals):.4f} median={statistics.median(vals):.4f} "
              f"max={max(vals):.4f} worst_seller={[(str(c), str(p)) for c, p in worst[0]]}")
    gaps = [float(r[2] - r[1]) for r in rows]
    print(f"{label} rnd-det gap median={statistics.median(gaps):.4f} max={max(gaps):.4f}")


def table2_census2():
    print("\n== 2. Census: two-point sellers (costs a<1, probs tenths) ==")
    sellers = []
    for a in (F(0), F(1, 4), F(1, 2)):
        for i in range(1, 10):
            sellers.append(check_seller([(a, F(i, 10)), (F(1), 1 - F(i, 10))]))
    report_census("2pt", census(sellers))


def table3_census3():
    print("\n== 3. Census: three-point sellers 0<a<1, probs tenths; grid refinement ==")
    sellers = []
    for a in (F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(3, 4)):
        for i in range(1, 9):
            for j in range(1, 10 - i):
                sellers.append(check_seller(
                    [(F(0), F(i, 10)), (a, F(j, 10)), (F(1), 1 - F(i + j, 10))]))
    rows = census(sellers)
    print(f"count={len(rows)}")
    report_census("3pt", rows)
    for step in (10, 20, 40):
        cs = [F(i, step) for i in range(step + 1)]
        rnd, support = randomised_guarantee(WORST3, cs)
        det = deterministic_guarantee(WORST3, cs)
        print(f"worst3 reserve grid 1/{step}: rnd={float(rnd):.4f} "
              f"det={float(det[0]):.4f} |supp|={len(support)} "
              f"(abstract three-cost guarantee 0.8496...)")


def table4_census4_search():
    print("\n== 4. Four-point sellers: structured census + seeded random search ==")
    sellers = []
    costs = [F(0), F(1, 3), F(2, 3), F(1)]
    for i in range(1, 8):
        for j in range(1, 9 - i):
            for k in range(1, 10 - i - j):
                probs = [F(i, 10), F(j, 10), F(k, 10), 1 - F(i + j + k, 10)]
                sellers.append(check_seller(list(zip(costs, probs))))
    rows = census(sellers)
    print(f"structured count={len(rows)}")
    report_census("4pt", rows)
    rng = random.Random(20261223)
    best = min(rows, key=lambda r: r[2])
    tried = 0
    for _ in range(240):
        cs4 = sorted({F(0), F(1)} | {F(rng.randint(1, 19), 20) for _ in range(2)})
        if len(cs4) < 4:
            continue
        cuts = sorted(rng.sample(range(1, 20), 3))
        probs = [F(cuts[0], 20), F(cuts[1] - cuts[0], 20),
                 F(cuts[2] - cuts[1], 20), F(20 - cuts[2], 20)]
        seller = check_seller(list(zip(cs4, probs)))
        rnd = randomised_guarantee(seller, cands(seller, GRID10))[0]
        tried += 1
        if rnd < best[2]:
            best = (seller, None, rnd, None)
    print(f"random search tried={tried} best rnd={float(best[2]):.4f} "
          f"seller={[(str(c), str(p)) for c, p in best[0]]}")
    cs = cands(best[0], GRID20)
    rnd, support = randomised_guarantee(best[0], cs)
    print(f"best refined grid20 rnd={float(rnd):.4f} |supp|={len(support)} "
          f"(abstract overall guarantee 0.80150...)")


def table5_curves():
    print("\n== 5. Worst 3-point seller: reserve curve and binding buyer values ==")
    for r in GRID10:
        g, v = inf_ratio(WORST3, r)
        print(f"r={float(r):.1f} det guarantee={float(g):.4f} worst v={float(v):.3f}")
    rnd, support = randomised_guarantee(WORST3, GRID20)
    print("randomised support:", [(str(r), round(float(p), 3)) for r, p in support])
    print(f"rnd guarantee={float(rnd):.4f} exact inf check="
          f"{float(reserve_dist_inf_ratio(WORST3, support)[0]):.4f} "
          f"at v={float(reserve_dist_inf_ratio(WORST3, support)[1]):.3f}")
    for v in [F(i, 8) for i in range(1, 17)]:
        w = sum(x * welfare(WORST3, v, r) for r, x in support)
        print(f"v={float(v):.3f} mixture ratio={float(w / opt_welfare(WORST3, v)):.4f}")


def table6_buyer_mixture():
    print("\n== 6. Buyer mixtures vs single value; value of knowing buyer dist ==")
    rnd, support = randomised_guarantee(WORST3, GRID20)
    buyers = [
        ("single v=1/4", [(F(1, 4), F(1))]),
        ("single v=1", [(F(1), F(1))]),
        ("half 1/4 half 1", [(F(1, 4), F(1, 2)), (F(1), F(1, 2))]),
        ("uniform 1/4,1/2,3/4,1", [(F(i, 4), F(1, 4)) for i in range(1, 5)]),
        ("mostly low", [(F(1, 4), F(9, 10)), (F(1), F(1, 10))]),
        ("mostly high", [(F(1, 4), F(1, 10)), (F(1), F(9, 10))]),
    ]
    for name, buyer in buyers:
        mix = mixture_ratio(WORST3, buyer, support)
        oracle = oracle_reserve(WORST3, buyer, GRID20)
        print(f"{name:26s} seller-only rnd ratio={float(mix):.4f} "
              f"oracle reserve ratio={float(oracle[0]):.4f} (r={float(oracle[1]):.2f})")


def table7_allowed_sets():
    print("\n== 7. Arbitrary allowed price sets vs reserve (worst 3-point seller) ==")
    grid = [F(0), F(1, 4), F(1, 2), F(3, 4), F(1)]
    best = None
    for size in range(1, 6):
        for subset in itertools.combinations(grid, size):
            g, v = allowed_set_guarantee(WORST3, subset)
            if best is None or g > best[0]:
                best = (g, subset, v)
    det = deterministic_guarantee(WORST3, GRID20)
    rnd, _ = randomised_guarantee(WORST3, GRID20)
    print(f"best allowed subset of quarter grid: {float(best[0]):.4f} "
          f"set={[str(p) for p in best[1]]} worst v={float(best[2]):.3f}")
    print(f"deterministic reserve={float(det[0]):.4f} randomised reserve={float(rnd):.4f}")
    for subset in ([F(0)], [F(1, 2)], [F(0), F(1, 2), F(1)], grid):
        g, v = allowed_set_guarantee(WORST3, subset)
        print(f"allowed={[str(p) for p in subset]} guarantee={float(g):.4f}")


def table8_misspecification():
    print("\n== 8. Misspecification: reserve optimised for F, seller is F' ==")
    rnd, support = randomised_guarantee(WORST3, GRID20)
    det = deterministic_guarantee(WORST3, GRID20)
    variants = [
        ("true F", WORST3),
        ("mass 0.1 low->high", check_seller([(F(0), F(1, 2)), (F(1, 2), F(1, 10)), (F(1), F(2, 5))])),
        ("mass 0.1 high->low", check_seller([(F(0), F(7, 10)), (F(1, 2), F(1, 10)), (F(1), F(1, 5))])),
        ("mid cost 1/2->3/4", check_seller([(F(0), F(3, 5)), (F(3, 4), F(1, 10)), (F(1), F(3, 10))])),
        ("mid cost 1/2->1/4", check_seller([(F(0), F(3, 5)), (F(1, 4), F(1, 10)), (F(1), F(3, 10))])),
        ("extra atom at 1/4", check_seller([(F(0), F(1, 2)), (F(1, 4), F(1, 10)),
                                            (F(1, 2), F(1, 10)), (F(1), F(3, 10))])),
    ]
    for name, seller in variants:
        g_rnd = reserve_dist_inf_ratio(seller, support)[0]
        g_det = inf_ratio(seller, det[1])[0]
        g_reopt = randomised_guarantee(seller, cands(seller))[0]
        print(f"{name:22s} rnd(F)={float(g_rnd):.4f} det(F)={float(g_det):.4f} "
              f"reoptimised rnd={float(g_reopt):.4f}")


def main():
    start = time.time()
    table1_families()
    table2_census2()
    table3_census3()
    table4_census4_search()
    table5_curves()
    table6_buyer_mixture()
    table7_allowed_sets()
    table8_misspecification()
    print(f"\ntotal {time.time() - start:.1f}s")


if __name__ == "__main__":
    main()
