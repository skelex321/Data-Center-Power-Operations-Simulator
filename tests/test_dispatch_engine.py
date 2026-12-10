
import unittest

from dispatch_engine import (
    simulate_dispatch,
    validate_dispatch,
    optimize_dispatch
)


class TestDispatchEngine(unittest.TestCase):

    def test_power_balance_and_limits(self):
        results = simulate_dispatch()

        self.assertIsNotNone(results)
        self.assertTrue(
            validate_dispatch(results, 10.0, 6.0)
        )

    def test_generator_disabled(self):
        results = simulate_dispatch(
            generator_enabled=False
        )

        self.assertIsNotNone(results)
        self.assertTrue(
            all(p == 0 for p in results["generator"])
        )

    def test_infeasible_dispatch(self):
        result = optimize_dispatch(
            demand=20.0,
            price=100.0,
            generator_capacity=6.0,
            grid_capacity=10.0,
            a=5.0,
            b=65.0
        )

        self.assertIsNone(result)

    def test_expected_hourly_dispatch(self):
        result = optimize_dispatch(
            demand=7.0,
            price=150.0,
            generator_capacity=6.0,
            grid_capacity=10.0,
            a=5.0,
            b=65.0
        )

        grid, generator, cost = result

        self.assertAlmostEqual(grid, 1.0)
        self.assertAlmostEqual(generator, 6.0)
        self.assertAlmostEqual(cost, 720.0)

    def test_cost_savings(self):
        results = simulate_dispatch()

        optimized = sum(results["optimized_cost"])
        grid_only = sum(results["grid_only_cost"])

        self.assertLessEqual(optimized, grid_only)


if __name__ == "__main__":
    unittest.main(verbosity=2)
