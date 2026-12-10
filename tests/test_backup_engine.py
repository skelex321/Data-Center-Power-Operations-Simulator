
import unittest

from backup_engine import (
    simulate_system,
    SOURCE_CODES,
    calculate_rms,
    classify_voltage
)

class TestBackupEngine(unittest.TestCase):

    def test_rms_calculation(self):
        samples = [1.0, -1.0, 1.0, -1.0]
        self.assertAlmostEqual(calculate_rms(samples), 1.0)

    def test_voltage_classification(self):
        self.assertEqual(classify_voltage(1.0), "NORMAL")
        self.assertEqual(classify_voltage(0.7), "VOLTAGE SAG")
        self.assertEqual(classify_voltage(0.0), "OUTAGE")

    def test_successful_generator_startup(self):
        result = simulate_system(
            generator_available=True,
            ups_capacity_kwh=90.0
        )

        self.assertIn(SOURCE_CODES["UPS"], result["sources"])
        self.assertIn(
            SOURCE_CODES["GENERATOR"], result["sources"]
        )
        self.assertAlmostEqual(result["downtime"], 0.0)

    def test_generator_failure(self):
        result = simulate_system(
            generator_available=False,
            ups_capacity_kwh=10.0
        )

        self.assertNotIn(
            SOURCE_CODES["GENERATOR"], result["sources"]
        )
        self.assertGreater(result["downtime"], 0.0)

    def test_insufficient_ups_power(self):
        result = simulate_system(
            it_load_mw=5.0,
            ups_power_mw=3.0,
            generator_available=False
        )

        self.assertIn(
            SOURCE_CODES["NO POWER"], result["sources"]
        )

    def test_battery_energy_and_availability(self):
        capacity_kwh = 10.0

        result = simulate_system(
            ups_capacity_kwh=capacity_kwh,
            generator_available=False
        )

        energy_used = (
            capacity_kwh / 1000.0
            * (1.0 - result["battery"][-1] / 100.0)
        )

        expected_used = sum(
            fraction * 5.0 * 0.05 / (3600.0 * 0.95)
            for fraction in result["supplied_fractions"]
            if fraction < 1.0
        )

        # Battery is depleted in the failure scenario.
        self.assertAlmostEqual(
            energy_used, capacity_kwh / 1000.0, places=6
        )

        self.assertTrue(
            all(0 <= charge <= 100
                for charge in result["battery"])
        )

        duration = result["step_times"][-1]
        expected_availability = (
            1 - result["downtime"] / duration
        ) * 100

        self.assertAlmostEqual(
            result["availability"],
            expected_availability,
            places=6
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
