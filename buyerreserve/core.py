"""Buyer-offering with a reserve in bilateral trade: exact small-scale lab.

Reconstruction from the abstract of arXiv:2612.34161 only.

Model (declared, exact with Fraction):
- Seller cost c ~ finite distribution F (known to the designer).
- Buyer value v >= 0 is NOT known to the designer when the reserve is
  chosen: the reserve may depend on F alone.  The guarantee of a reserve
  r is inf over buyer values v of W(v, r) / OPT(v), because a buyer
  distribution's ratio is an OPT-weighted average of single-value ratios.
- Buyer observes r and makes a take-it-or-leave-it offer p >= r
  (p <= v, or no offer when r > v) maximising (v - p) * P(c <= p).
  Seller accepts iff c <= p.  The guarantee is an infimum over v, so
  at buyer-indifference values the binding case is the left limit
  v -> v- (among tied offers the buyer then prefers lower acceptance);
  both the exact value and the left limit are evaluated.
- Welfare W = E[c] + E[(v - c) * 1{trade}];  OPT(v) = E[max(v, c)].

inf_v is computed exactly: between consecutive critical values of v
(cost points, r, buyer indifference values between two offer levels)
both W and OPT are affine in v, so their ratio is monotone and the
minimum sits at a breakpoint (ratio -> 1 as v -> 0 and v -> infinity).

sup_r is taken over a declared candidate set of reserves, so the
reported deterministic guarantee is an achievable lower bound on the
true sup_r inf_v.  The randomised-reserve value is the exact LP optimum
over the same candidate reserves against all critical buyer values
(a mixture's ratio is likewise monotone between breakpoints).
"""
from fractions import Fraction as F
import math


def check_seller(seller):
    seller = [(F(c), F(p)) for c, p in seller]
    assert seller and all(c >= 0 and p > 0 for c, p in seller)
    assert sum(p for _, p in seller) == 1
    costs = [c for c, _ in seller]
    assert len(set(costs)) == len(costs)
    return sorted(seller)


def acceptance(seller, p):
    return sum(prob for c, prob in seller if c <= p)


def expected_cost(seller):
    return sum(c * prob for c, prob in seller)


def opt_welfare(seller, v):
    return sum(prob * max(F(v), c) for c, prob in seller)


def buyer_offer(seller, v, r, side="exact"):
    """Optimal offer price, or None if the buyer cannot/will not offer.

    side="left" evaluates the limit as the buyer value approaches v
    from below: offers p = v are excluded and utility ties break
    toward lower acceptance probability."""
    v, r = F(v), F(r)
    if r > v or (side == "left" and r >= v):
        return None
    prices = sorted({r} | {c for c, _ in seller
                           if r <= c and (c < v if side == "left" else c <= v)})
    best = None
    for p in prices:
        acc = acceptance(seller, p)
        tie = -acc if side == "left" else acc
        key = ((v - p) * acc, tie, -p)
        if best is None or key > best[0]:
            best = (key, p)
    return best[1]


def welfare(seller, v, r, side="exact"):
    v = F(v)
    base = expected_cost(seller)
    p = buyer_offer(seller, v, r, side)
    if p is None:
        return base
    gains = sum(prob * (v - c) for c, prob in seller if c <= p)
    return base + gains


def ratio(seller, v, r, side="exact"):
    return welfare(seller, v, r, side) / opt_welfare(seller, v)


def v_critical(seller, r):
    """All breakpoints of v where the ratio can attain its minimum."""
    r = F(r)
    costs = [c for c, _ in seller]
    cand = {F(0), r, *costs}
    prices = sorted({r} | {c for c in costs if c >= r})
    for p in prices:
        fp = acceptance(seller, p)
        for q in prices:
            fq = acceptance(seller, q)
            if fp != fq:
                v = (p * fp - q * fq) / (fp - fq)
                if v >= 0:
                    cand.add(v)
    return sorted(cand)


def inf_ratio(seller, r):
    """Exact inf_v W(v, r)/OPT(v) and a worst buyer value."""
    vals = [(ratio(seller, v, r, side), v)
            for v in v_critical(seller, r) if v > 0
            for side in ("exact", "left")]
    return min(vals)


def reserve_candidates(seller):
    """Declared candidate reserves: 0, cost points, simple multiples and
    a geometric grid between min(cost)/4 and 2*max(cost)."""
    costs = [c for c, _ in seller]
    cand = {F(0), *costs}
    for c in costs:
        for mult in (F(1, 2), F(3, 4), F(5, 4), F(3, 2), F(2)):
            cand.add(c * mult)
    lo = float(min(costs)) / 4 if min(costs) > 0 else 0.25
    hi = float(max(costs)) * 2
    if hi > lo > 0:
        for i in range(97):
            cand.add(F(math.exp(math.log(lo) + (math.log(hi) - math.log(lo)) * i / 96))
                     .limit_denominator(10 ** 6))
    return sorted(cand)


def deterministic_guarantee(seller, candidates=None):
    """Best candidate reserve: (guarantee, reserve, worst buyer value)."""
    if candidates is None:
        candidates = reserve_candidates(seller)
    best = None
    for r in candidates:
        g, v = inf_ratio(seller, r)
        if best is None or g > best[0]:
            best = (g, r, v)
    return best


def fixed_price_welfare(seller, v, price, side="exact"):
    base = expected_cost(seller)
    if price > v or (side == "left" and price >= v):
        return base
    return base + sum(prob * (v - c) for c, prob in seller if c <= price)


def fixed_price_guarantee(seller):
    """Best fixed price (chosen from F alone); price at a cost point is
    optimal since acceptance is constant between cost points while a
    lower price only widens the set of buyer values that trade."""
    best = None
    for price in [c for c, _ in seller]:
        cand = sorted({F(0), price, *[c for c, _ in seller]})
        vals = [(fixed_price_welfare(seller, v, price, side)
                 / opt_welfare(seller, v), v)
                for v in cand if v > 0 for side in ("exact", "left")]
        g, v = min(vals)
        if best is None or g > best[0]:
            best = (g, price, v)
    return best


def _simplex_max(c, a_rows, b):
    """Maximise c.x subject to a_rows x <= b, x >= 0, exact Fraction.

    Bland's rule tableau simplex; assumes b >= 0 (feasible origin).
    Returns (value, x)."""
    n = len(c)
    m = len(a_rows)
    # tableau rows: constraints + objective; columns: x, slacks, rhs
    tab = []
    for i, row in enumerate(a_rows):
        tab.append(list(row) + [F(1) if j == i else F(0) for j in range(m)] + [b[i]])
    tab.append([-x for x in c] + [F(0)] * m + [F(0)])
    basis = [n + i for i in range(m)]
    while True:
        obj = tab[-1]
        enter = next((j for j in range(n + m) if obj[j] < 0), None)
        if enter is None:
            break
        leave, best_ratio = None, None
        for i in range(m):
            if tab[i][enter] > 0:
                ratio_i = tab[i][-1] / tab[i][enter]
                if (best_ratio is None or ratio_i < best_ratio
                        or (ratio_i == best_ratio and basis[i] < basis[leave])):
                    leave, best_ratio = i, ratio_i
        assert leave is not None, "unbounded LP"
        piv = tab[leave][enter]
        tab[leave] = [x / piv for x in tab[leave]]
        for i in range(m + 1):
            if i != leave and tab[i][enter] != 0:
                factor = tab[i][enter]
                tab[i] = [x - factor * y for x, y in zip(tab[i], tab[leave])]
        basis[leave] = enter
    x = [F(0)] * n
    for i, var in enumerate(basis):
        if var < n:
            x[var] = tab[i][-1]
    return tab[-1][-1], x


def randomised_guarantee(seller, candidates=None):
    """Exact LP: distribution over candidate reserves (announced before
    the buyer offers) maximising the worst-case ratio over critical
    buyer values.  Returns (guarantee, [(reserve, prob), ...])."""
    if candidates is None:
        candidates = reserve_candidates(seller)
    vset = set()
    for r in candidates:
        vset.update(v for v in v_critical(seller, r) if v > 0)
    vs = sorted(vset)
    # variables: x_r (probabilities), t (guarantee); maximise t
    # sum_r x_r W(v, r) - t OPT(v) >= 0 ; sum x_r = 1 ; x, t >= 0
    n = len(candidates)
    # Eliminate x_last = 1 - sum_{r<last} x_r so the simplex starts at a
    # feasible origin (all rhs >= 0); t stays explicit.
    rows, rhs = [], []
    last = candidates[-1]
    for v in vs:
        for side in ("exact", "left"):
            w_last = welfare(seller, v, last, side)
            rows.append([-(welfare(seller, v, r, side) - w_last)
                         for r in candidates[:-1]] + [opt_welfare(seller, v)])
            rhs.append(w_last)
    rows.append([F(1)] * (n - 1) + [F(0)])
    rhs.append(F(1))
    c = [F(0)] * (n - 1) + [F(1)]
    value, x = _simplex_max(c, rows, rhs)
    probs = x[:-1] + [1 - sum(x[:-1])]
    support = [(r, p) for r, p in zip(candidates, probs) if p > 0]
    return value, support


def allowed_set_guarantee(seller, allowed):
    """Buyer may only offer prices in `allowed` (a finite set); exact
    inf_v ratio.  Used to compare arbitrary restrictions with a reserve."""
    allowed = sorted(F(p) for p in allowed)

    def welfare_allowed(v, side="exact"):
        base = expected_cost(seller)
        best = None
        for p in allowed:
            if p > v or (side == "left" and p >= v):
                continue
            acc = acceptance(seller, p)
            key = ((v - p) * acc, -acc if side == "left" else acc, -p)
            if best is None or key > best[0]:
                best = (key, p)
        if best is None:
            return base
        return base + sum(prob * (v - c) for c, prob in seller if c <= best[1])

    cand = {F(0), *allowed, *[c for c, _ in seller]}
    for p in allowed:
        fp = acceptance(seller, p)
        for q in allowed:
            fq = acceptance(seller, q)
            if fp != fq:
                v = (p * fp - q * fq) / (fp - fq)
                if v >= 0:
                    cand.add(v)
    vals = [(welfare_allowed(v, side) / opt_welfare(seller, v), v)
            for v in sorted(cand) if v > 0 for side in ("exact", "left")]
    return min(vals)


def equal_revenue_seller(k):
    """Costs 1, 2, 4, ..., 2^k with P(c >= 2^j) = 2^-j (equal revenue:
    price times survival probability is constant along the support)."""
    seller = [(F(2) ** j, F(1, 2) ** (j + 1)) for j in range(k)]
    seller.append((F(2) ** k, F(1, 2) ** k))
    return check_seller(seller)


def uniform_seller(n):
    return check_seller([(F(i), F(1, n)) for i in range(1, n + 1)])


def equal_revenue_seller01(k):
    """Costs 0, 1/2, 3/4, ..., 1 - 2^-k on [0, 1] with
    P(c >= 1 - 2^-j) = 2^-(j+1): survival probability halves each time
    the gap to 1 halves (discrete equal-revenue shape)."""
    seller = [(F(0), F(1, 2))]
    seller += [(1 - F(1, 2) ** j, F(1, 2) ** (j + 1)) for j in range(1, k)]
    seller.append((1 - F(1, 2) ** k, F(1, 2) ** k))
    return check_seller(seller)


def mixture_welfare(seller, buyer, reserve_dist):
    """Expected welfare when buyer value ~ buyer (finite distribution)
    and the announced reserve ~ reserve_dist [(r, prob), ...]."""
    total = F(0)
    for v, q in buyer:
        for r, x in reserve_dist:
            total += q * x * welfare(seller, v, r)
    return total


def mixture_ratio(seller, buyer, reserve_dist):
    opt = sum(q * opt_welfare(seller, v) for v, q in buyer)
    return mixture_welfare(seller, buyer, reserve_dist) / opt


def oracle_reserve(seller, buyer, candidates):
    """Best deterministic reserve when the designer also knows the buyer
    distribution (contrast with the seller-only guarantee)."""
    best = None
    for r in candidates:
        val = mixture_ratio(seller, buyer, [(r, F(1))])
        if best is None or val > best[0]:
            best = (val, r)
    return best


def reserve_dist_inf_ratio(seller, reserve_dist):
    """Exact inf_v ratio of a randomised reserve (both sides of every
    critical buyer value of every reserve in the support)."""
    vset = set()
    for r, _ in reserve_dist:
        vset.update(v for v in v_critical(seller, r) if v > 0)
    vals = []
    for v in sorted(vset):
        for side in ("exact", "left"):
            w = sum(x * welfare(seller, v, r, side) for r, x in reserve_dist)
            vals.append((w / opt_welfare(seller, v), v))
    return min(vals)
