import unittest
from fractions import Fraction as F

from buyerreserve.core import (
    allowed_set_guarantee, buyer_offer, check_seller,
    deterministic_guarantee, equal_revenue_seller01, expected_cost,
    fixed_price_guarantee, inf_ratio, mixture_ratio, opt_welfare,
    oracle_reserve, randomised_guarantee, ratio,
    reserve_dist_inf_ratio, welfare,
)

WORST3 = check_seller([(F(0), F(3, 5)), (F(1, 2), F(1, 10)), (F(1), F(3, 10))])
GRID20 = [F(i, 20) for i in range(21)]


class TestModel(unittest.TestCase):
    def test_seller_validation(self):
        with self.assertRaises(AssertionError):
            check_seller([(F(0), F(1, 2))])
        with self.assertRaises(AssertionError):
            check_seller([(F(0), F(1, 2)), (F(0), F(1, 2))])

    def test_opt_and_baseline(self):
        self.assertEqual(expected_cost(WORST3), F(7, 20))
        self.assertEqual(opt_welfare(WORST3, F(0)), F(7, 20))
        self.assertEqual(opt_welfare(WORST3, F(2)), F(2))

    def test_buyer_offer_respects_reserve(self):
        self.assertIsNone(buyer_offer(WORST3, F(1, 4), F(1, 2)))
        self.assertGreaterEqual(buyer_offer(WORST3, F(1), F(3, 10)), F(3, 10))

    def test_buyer_offer_utility_maximal(self):
        seller = equal_revenue_seller01(4)
        v, r = F(3, 4), F(1, 10)
        p = buyer_offer(seller, v, r)
        from buyerreserve.core import acceptance
        util = (v - p) * acceptance(seller, p)
        for q in [F(i, 40) for i in range(4, 31)]:
            self.assertGreaterEqual(util, (v - q) * acceptance(seller, q))

    def test_left_limit_below_exact_at_indifference(self):
        # v = 1/4 is binding from the left for the randomised optimum;
        # a single reserve r = 1/4 blocks buyer values just below it.
        exact = ratio(WORST3, F(1, 4), F(1, 4), "exact")
        left = ratio(WORST3, F(1, 4), F(1, 4), "left")
        self.assertLess(left, exact)
        self.assertEqual(left, expected_cost(WORST3) / opt_welfare(WORST3, F(1, 4)))

    def test_inf_ratio_matches_fine_grid(self):
        seller = equal_revenue_seller01(3)
        g, _ = inf_ratio(seller, F(3, 20))
        grid_min = min(ratio(seller, F(i, 200), F(3, 20)) for i in range(1, 601))
        self.assertLessEqual(g, grid_min)
        self.assertLess(grid_min - g, F(1, 50))

    def test_welfare_between_baseline_and_opt(self):
        seller = equal_revenue_seller01(5)
        for v in (F(1, 8), F(1, 2), F(1), F(3)):
            for r in (F(0), F(1, 5), F(3, 5)):
                self.assertLessEqual(expected_cost(seller), welfare(seller, v, r))
                self.assertLessEqual(welfare(seller, v, r), opt_welfare(seller, v))


class TestGuarantees(unittest.TestCase):
    def test_randomised_beats_deterministic_worst3(self):
        det = deterministic_guarantee(WORST3, GRID20)
        rnd, support = randomised_guarantee(WORST3, GRID20)
        self.assertGreater(rnd, det[0] + F(1, 20))
        self.assertEqual(sum(p for _, p in support), 1)
        self.assertEqual(reserve_dist_inf_ratio(WORST3, support)[0], rnd)

    def test_worst3_near_three_cost_constant(self):
        rnd, _ = randomised_guarantee(WORST3, [F(i, 40) for i in range(41)])
        self.assertLess(abs(float(rnd) - 0.8496), 0.002)

    def test_two_point_fixed_price_perfect(self):
        seller = check_seller([(F(1, 4), F(3, 10)), (F(1), F(7, 10))])
        self.assertEqual(fixed_price_guarantee(seller)[0], 1)

    def test_fixed_price_can_be_bad(self):
        seller = check_seller([(F(0), F(2, 5)), (F(1, 3), F(1, 2)), (F(1), F(1, 10))])
        self.assertEqual(fixed_price_guarantee(seller)[0], F(2, 3))

    def test_no_reserve_worst3(self):
        self.assertEqual(inf_ratio(WORST3, F(0))[0], F(37, 50))

    def test_equal_revenue_family(self):
        for k in range(1, 5):
            seller = equal_revenue_seller01(k)
            self.assertEqual(sum(p for _, p in seller), 1)
            rnd, _ = randomised_guarantee(seller, GRID20)
            self.assertGreater(rnd, F(17, 20))

    def test_mixture_ratio_above_guarantee(self):
        rnd, support = randomised_guarantee(WORST3, GRID20)
        buyer = [(F(1, 4), F(1, 2)), (F(1), F(1, 2))]
        self.assertGreaterEqual(mixture_ratio(WORST3, buyer, support), rnd)

    def test_oracle_knowing_buyer_single_value(self):
        val, _ = oracle_reserve(WORST3, [(F(1, 4), F(1))], GRID20)
        self.assertEqual(val, 1)

    def test_allowed_singleton_is_fixed_price(self):
        g, _ = allowed_set_guarantee(WORST3, [F(0)])
        self.assertEqual(g, F(19, 20))

    def test_allowed_set_no_better_than_no_reserve_when_full(self):
        g, _ = allowed_set_guarantee(WORST3, [F(0), F(1, 4), F(1, 2), F(3, 4), F(1)])
        self.assertEqual(g, inf_ratio(WORST3, F(0))[0])

    def test_scale_invariance(self):
        scaled = check_seller([(c * 3, p) for c, p in WORST3])
        g1, _ = inf_ratio(WORST3, F(3, 20))
        g2, _ = inf_ratio(scaled, F(9, 20))
        self.assertEqual(g1, g2)


if __name__ == "__main__":
    unittest.main()
