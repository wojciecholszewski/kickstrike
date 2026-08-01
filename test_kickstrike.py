"""Tests. Run with: python3 -m unittest -v

Most of these build a synthetic pool so they run without the 49 MB CSV.
The balance test at the bottom needs the real data and is skipped without it.
"""

from __future__ import annotations

import random
import unittest

import main
from data import (DATA_PATH, MIN_ODDS, MAX_ODDS, Project, Stats, days_bracket,
                  draw_offers, goal_bracket)
from game import MIN_STAKE, STARTING_CAPITAL, UPKEEP, Game


def make_project(**kwargs) -> Project:
    defaults = dict(name="Test", category="Games", subcategory="Tabletop Games",
                    country="United States", goal=1_000.0, pledged=1_500.0,
                    backers=50, days=30, year=2014, funded=True)
    return Project(**{**defaults, **kwargs})


def make_pool() -> list[Project]:
    """Two categories with deliberately different, well-sampled success rates."""
    pool = []
    for i in range(600):
        pool.append(make_project(
            category="Games", subcategory="Tabletop Games", goal=1_000.0,
            funded=i % 10 < 8,  # 80%
        ))
        pool.append(make_project(
            category="Technology", subcategory="Apps", goal=50_000.0, days=55,
            funded=i % 10 < 1,  # 10%
        ))
    return pool


class TestBrackets(unittest.TestCase):
    def test_goal_bracket_is_ordered(self):
        brackets = [goal_bracket(g) for g in (100, 750, 3_000, 80_000, 400_000)]
        self.assertEqual(brackets, sorted(brackets))
        self.assertEqual(len(set(brackets)), 5)

    def test_boundary_lands_in_lower_bracket(self):
        self.assertEqual(goal_bracket(500), goal_bracket(499))
        self.assertLess(goal_bracket(500), goal_bracket(501))

    def test_days_bracket(self):
        self.assertLess(days_bracket(15), days_bracket(50))


class TestStats(unittest.TestCase):
    def setUp(self):
        self.stats = Stats.compute(make_pool())

    def test_rates_reflect_the_data(self):
        self.assertAlmostEqual(self.stats.by_category["Games"], 0.8, places=2)
        self.assertAlmostEqual(self.stats.by_category["Technology"], 0.1, places=2)

    def test_small_slices_are_dropped(self):
        """A slice under MIN_SAMPLE must not be taught as if it were solid."""
        pool = make_pool() + [make_project(category="Dance", subcategory="Dance")] * 5
        self.assertNotIn("Dance", Stats.compute(pool).by_category)

    def test_harder_goals_pay_better(self):
        cheap = make_project(goal=1_000.0)
        pricey = make_project(goal=50_000.0, category="Technology",
                              subcategory="Apps", days=55)
        self.assertGreater(self.stats.odds(pricey), self.stats.odds(cheap))

    def test_odds_stay_within_bounds(self):
        for goal in (100, 1_000, 500_000):
            odds = self.stats.odds(make_project(goal=float(goal)))
            self.assertGreaterEqual(odds, MIN_ODDS)
            self.assertLessEqual(odds, MAX_ODDS)

    def test_odds_ignore_everything_but_the_goal(self):
        """The whole design rests on this: odds must not leak the other signals."""
        good = make_project(goal=5_000.0, category="Games",
                            subcategory="Tabletop Games", days=20)
        bad = make_project(goal=5_000.0, category="Technology",
                           subcategory="Apps", days=55, country="Germany")
        self.assertEqual(self.stats.odds(good), self.stats.odds(bad))

    def test_estimate_ranks_the_good_bet_higher(self):
        good = make_project(category="Games", subcategory="Tabletop Games")
        bad = make_project(category="Technology", subcategory="Apps",
                           goal=50_000.0, days=55)
        self.assertGreater(self.stats.estimate(good), self.stats.estimate(bad))

    def test_estimate_stays_a_probability(self):
        for p in make_pool():
            self.assertTrue(0.0 < self.stats.estimate(p) <= 1.0)

    def test_lesson_reports_a_weak_slice_as_below_average(self):
        # Matches how Apps appear in the pool, so every signal agrees.
        lesson = self.stats.lesson(make_project(
            category="Technology", subcategory="Apps", goal=50_000.0, days=55))
        self.assertIn("%", lesson)
        self.assertIn("below", lesson)

    def test_lesson_reports_a_strong_slice_as_above_average(self):
        lesson = self.stats.lesson(make_project(
            category="Games", subcategory="Tabletop Games", goal=1_000.0, days=30))
        self.assertIn("above", lesson)

    def test_cache_roundtrip_preserves_stats(self):
        import marshal
        restored = Stats(marshal.loads(marshal.dumps(self.stats.tables)))
        self.assertEqual(restored.overall, self.stats.overall)
        self.assertEqual(restored.by_category, self.stats.by_category)


class TestOffers(unittest.TestCase):
    def test_offers_differ_by_category(self):
        pool = make_pool() + [make_project(category="Dance", subcategory="Dance")
                              for _ in range(600)]
        for _ in range(50):
            categories = [p.category for p in draw_offers(pool, 3)]
            self.assertEqual(len(set(categories)), 3)

    def test_lopsided_pool_still_yields_distinct_categories(self):
        """A dominant category must not crowd the smaller ones off the table.

        Offers still follow the real distribution, so a category rarer than
        roughly 1-in-60 is legitimately allowed to miss a given round.
        """
        pool = ([make_project(category="Games") for _ in range(3_000)]
                + [make_project(category="Dance") for _ in range(300)]
                + [make_project(category="Theater") for _ in range(300)])
        for _ in range(20):
            categories = [p.category for p in draw_offers(pool, 3)]
            self.assertEqual(len(set(categories)), 3)

    def test_falls_back_when_the_pool_lacks_categories(self):
        pool = [make_project(category="Games") for _ in range(50)]
        self.assertEqual(len(draw_offers(pool, 3)), 3)


class TestGame(unittest.TestCase):
    def setUp(self):
        pool = make_pool()
        self.game = Game(pool, Stats.compute(pool), total_rounds=20)

    def test_winning_bet_pays_the_odds(self):
        project = make_project(funded=True, goal=1_000.0)
        odds = self.game.stats.odds(project)
        result = self.game.back(project, 100.0)
        self.assertAlmostEqual(result.returned, 100.0 * odds)
        self.assertAlmostEqual(self.game.capital, STARTING_CAPITAL - 100 + 100 * odds)

    def test_losing_bet_costs_the_stake(self):
        self.game.back(make_project(funded=False), 250.0)
        self.assertAlmostEqual(self.game.capital, STARTING_CAPITAL - 250)

    def test_stake_cannot_exceed_capital(self):
        result = self.game.back(make_project(funded=False), 10_000.0)
        self.assertAlmostEqual(result.stake, STARTING_CAPITAL)
        self.assertAlmostEqual(self.game.capital, 0.0)

    def test_stake_respects_the_minimum(self):
        result = self.game.back(make_project(funded=False), 1.0)
        self.assertAlmostEqual(result.stake, MIN_STAKE)

    def test_upkeep_scales_so_every_length_costs_the_same(self):
        totals = {rounds: UPKEEP[rounds] * rounds for rounds in (10, 20, 50)}
        self.assertTrue(all(140 <= t <= 165 for t in totals.values()), totals)

    def test_upkeep_never_pushes_capital_negative(self):
        self.game.capital = 3.0
        self.game.pay_upkeep()
        self.assertAlmostEqual(self.game.capital, 0.0)
        self.assertTrue(self.game.bankrupt)

    def test_game_ends_on_bankruptcy(self):
        self.game.capital = 0.0
        self.assertTrue(self.game.over)

    def test_game_ends_after_the_last_round(self):
        self.game.round = 21
        self.assertTrue(self.game.over)

    def test_best_offer_picks_the_highest_value(self):
        good = make_project(category="Games", subcategory="Tabletop Games")
        bad = make_project(category="Technology", subcategory="Apps",
                           goal=50_000.0, days=55)
        self.assertIs(self.game.best_offer([bad, good]), good)

    def test_scorecard_counts_hits_per_category(self):
        self.game.back(make_project(category="Games", funded=True), 50.0)
        self.game.back(make_project(category="Games", funded=False), 50.0)
        category, backed, hits, rate = self.game.scorecard()[0]
        self.assertEqual((category, backed, hits, rate), ("Games", 2, 1, 0.5))


class TestInputParsing(unittest.TestCase):
    def setUp(self):
        pool = make_pool()
        self.game = Game(pool, Stats.compute(pool), total_rounds=20)
        self.offers = [make_project() for _ in range(3)]

    def parse(self, raw):
        return main.parse(raw, self.game, self.offers)

    def test_bare_letter_uses_the_default_stake(self):
        self.assertEqual(self.parse("A"), (0, self.game.default_stake()))

    def test_explicit_amount(self):
        self.assertEqual(self.parse("B 400"), (1, 400.0))

    def test_dollar_sign_is_ignored(self):
        self.assertEqual(self.parse("C $250"), (2, 250.0))

    def test_percentage_of_capital(self):
        self.assertEqual(self.parse("A 25%"), (0, STARTING_CAPITAL * 0.25))

    def test_lowercase_works(self):
        self.assertEqual(self.parse("b 100"), (1, 100.0))

    def test_rejects_unknown_letter_and_junk(self):
        for raw in ("Z", "", "   ", "AB", "A abc", "hello"):
            self.assertIsNone(self.parse(raw), raw)


@unittest.skipUnless(DATA_PATH.exists(), "needs the real dataset")
class TestBalance(unittest.TestCase):
    """The point of the redesign: reading the market must beat not reading it."""

    @classmethod
    def setUpClass(cls):
        from data import load_data
        cls.projects, cls.stats = load_data()

    def play(self, choose, runs=400, rounds=20):
        random.seed(1234)
        wins = 0
        for _ in range(runs):
            game = Game(self.projects, self.stats, total_rounds=rounds)
            while not game.over:
                game.pay_upkeep()
                if game.bankrupt:
                    break
                offers = game.offers()
                pick = choose(game, offers)
                game.back(pick, game.capital * 0.2) if pick else game.skip()
                game.round += 1
            wins += game.capital > STARTING_CAPITAL
        return wins / runs

    def test_skill_beats_luck_beats_bad_play(self):
        skilled = self.play(lambda g, o: g.best_offer(o))
        blind = self.play(lambda g, o: o[0])
        awful = self.play(lambda g, o: min(o, key=g.stats.value))
        self.assertGreater(skilled, blind + 0.15, (skilled, blind))
        self.assertGreater(blind, awful, (blind, awful))

    def test_sitting_out_is_a_losing_strategy(self):
        self.assertEqual(self.play(lambda g, o: None), 0.0)

    def test_real_odds_span_a_useful_range(self):
        odds = [self.stats.odds(p) for p in self.projects[:20_000]]
        self.assertLess(min(odds), 2.0)
        self.assertGreater(max(odds), 4.0)


if __name__ == "__main__":
    unittest.main()
