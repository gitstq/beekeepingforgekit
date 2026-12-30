import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date

from beekeepingforgekit import (
    box_preset, colony_strength_label, emergence_date, estimate_population,
    frames_for_population, frames_that_fit, harvestable_honey,
    hive_volume_litres, honey_from_frames, honey_moisture_from_brix,
    syrup_for_total_mass, syrup_from_sugar, syrup_from_water, varroa_load,
    winter_feed_plan, winter_reserve_kg,
)
from beekeepingforgekit.cli import main


def run_cli(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class PopulationTests(unittest.TestCase):
    def test_full_frames(self):
        self.assertEqual(estimate_population(10), 20000)

    def test_partial_coverage(self):
        self.assertEqual(estimate_population(10, coverage=0.5), 10000)

    def test_custom_bees_per_frame(self):
        self.assertEqual(estimate_population(8, bees_per_frame=1500), 12000)

    def test_zero_frames(self):
        self.assertEqual(estimate_population(0), 0)

    def test_coverage_over_one_rejected(self):
        with self.assertRaises(ValueError):
            estimate_population(5, coverage=1.5)

    def test_negative_frames_rejected(self):
        with self.assertRaises(ValueError):
            estimate_population(-1)

    def test_frames_for_population_inverse(self):
        self.assertAlmostEqual(frames_for_population(20000), 10.0)

    def test_strength_labels(self):
        self.assertEqual(colony_strength_label(3000), "very_weak")
        self.assertEqual(colony_strength_label(10000), "weak")
        self.assertEqual(colony_strength_label(20000), "moderate")
        self.assertEqual(colony_strength_label(40000), "strong")
        self.assertEqual(colony_strength_label(60000), "very_strong")


class HoneyTests(unittest.TestCase):
    def test_honey_from_frames(self):
        self.assertAlmostEqual(honey_from_frames(10), 25.0)

    def test_honey_capped_ratio(self):
        self.assertAlmostEqual(honey_from_frames(10, capped_ratio=0.8), 20.0)

    def test_capped_ratio_validation(self):
        with self.assertRaises(ValueError):
            honey_from_frames(10, capped_ratio=2)

    def test_winter_reserve_climates(self):
        self.assertEqual(winter_reserve_kg("mild"), 15.0)
        self.assertEqual(winter_reserve_kg("cold", colonies=3), 75.0)

    def test_winter_reserve_bad_climate(self):
        with self.assertRaises(ValueError):
            winter_reserve_kg("tropical")

    def test_harvestable_above_reserve(self):
        result = harvestable_honey(35, climate="temperate")
        self.assertEqual(result["harvestable_kg"], 15.0)
        self.assertEqual(result["shortfall_kg"], 0.0)

    def test_harvestable_below_reserve(self):
        result = harvestable_honey(12, climate="temperate")
        self.assertEqual(result["harvestable_kg"], 0.0)
        self.assertEqual(result["shortfall_kg"], 8.0)

    def test_harvestable_explicit_reserve(self):
        self.assertEqual(harvestable_honey(30, reserve_kg=18)["harvestable_kg"], 12.0)


class SyrupTests(unittest.TestCase):
    def test_one_to_one_from_sugar(self):
        recipe = syrup_from_sugar(5, "1:1")
        self.assertEqual(recipe.water_litres, 5.0)
        self.assertEqual(recipe.total_mass_kg, 10.0)
        self.assertAlmostEqual(recipe.sugar_fraction, 0.5)

    def test_two_to_one_from_sugar(self):
        recipe = syrup_from_sugar(10, "2:1")
        self.assertEqual(recipe.water_litres, 5.0)
        self.assertAlmostEqual(recipe.sugar_fraction, 2 / 3)

    def test_from_water(self):
        recipe = syrup_from_water(4, "2:1")
        self.assertEqual(recipe.sugar_kg, 8.0)

    def test_for_total_mass(self):
        recipe = syrup_for_total_mass(15, "2:1")
        self.assertAlmostEqual(recipe.sugar_kg, 10.0)
        self.assertAlmostEqual(recipe.water_kg, 5.0)

    def test_numeric_ratio(self):
        self.assertEqual(syrup_from_sugar(6, 2).water_kg, 3.0)

    def test_bad_ratio(self):
        with self.assertRaises(ValueError):
            syrup_from_sugar(5, "lots")

    def test_zero_sugar_rejected(self):
        with self.assertRaises(ValueError):
            syrup_from_sugar(0, "1:1")


class HiveTests(unittest.TestCase):
    def test_volume(self):
        self.assertAlmostEqual(hive_volume_litres(50, 40, 25), 50.0)

    def test_preset_deep(self):
        info = box_preset("langstroth_deep_10")
        self.assertEqual(info["standard_frames"], 10)
        self.assertAlmostEqual(info["volume_litres"], 46.5 * 37.5 * 24.4 / 1000)

    def test_preset_case_insensitive(self):
        self.assertEqual(box_preset("NUC_5")["standard_frames"], 5)

    def test_unknown_preset(self):
        with self.assertRaises(ValueError):
            box_preset("castle")

    def test_frames_that_fit(self):
        self.assertEqual(frames_that_fit(37.5, 3.5), 10)

    def test_frames_that_fit_tight(self):
        self.assertEqual(frames_that_fit(3.0, 3.5), 0)

    def test_frames_with_clearance(self):
        self.assertEqual(frames_that_fit(37.5, 3.5, end_clearance_cm=3.0), 9)


class WinterFeedTests(unittest.TestCase):
    def test_plan_deficit_and_sugar(self):
        plan = winter_feed_plan(colonies=1, months=5, current_stores_kg=8,
                                climate="temperate")
        self.assertEqual(plan["stores_needed_kg"], 20.0)  # reserve beats 12.5 consumption
        self.assertEqual(plan["deficit_kg"], 12.0)
        self.assertAlmostEqual(plan["sugar_kg"], 15.0)  # 12 / 0.8
        self.assertAlmostEqual(plan["water_litres"], 7.5)  # 2:1

    def test_plan_no_deficit(self):
        plan = winter_feed_plan(current_stores_kg=30)
        self.assertEqual(plan["deficit_kg"], 0.0)
        self.assertEqual(plan["sugar_kg"], 0.0)

    def test_plan_long_winter_consumption_dominates(self):
        plan = winter_feed_plan(months=10, climate="mild")
        self.assertEqual(plan["expected_consumption_kg"], 25.0)
        self.assertEqual(plan["stores_needed_kg"], 25.0)

    def test_plan_multiple_colonies(self):
        plan = winter_feed_plan(colonies=4, current_stores_kg=20)
        self.assertEqual(plan["reserve_target_kg"], 80.0)
        self.assertEqual(plan["deficit_kg"], 60.0)

    def test_efficiency_validation(self):
        with self.assertRaises(ValueError):
            winter_feed_plan(conversion_efficiency=1.5)


class HealthAndBroodTests(unittest.TestCase):
    def test_varroa_low(self):
        self.assertEqual(varroa_load(1, 300)["level"], "low")

    def test_varroa_moderate(self):
        result = varroa_load(6, 300)
        self.assertAlmostEqual(result["percent"], 2.0)
        self.assertEqual(result["level"], "moderate")

    def test_varroa_high(self):
        self.assertEqual(varroa_load(12, 300)["level"], "high")

    def test_worker_emergence(self):
        self.assertEqual(emergence_date("2026-04-01", "worker"), date(2026, 4, 22))

    def test_queen_emergence_from_date(self):
        self.assertEqual(emergence_date(date(2026, 4, 1), "queen"), date(2026, 4, 17))

    def test_bad_caste(self):
        with self.assertRaises(ValueError):
            emergence_date("2026-04-01", "king")

    def test_moisture_from_brix(self):
        self.assertAlmostEqual(honey_moisture_from_brix(72), 16.48)

    def test_moisture_clamped(self):
        self.assertEqual(honey_moisture_from_brix(90), 10.0)


class CliTests(unittest.TestCase):
    def test_cli_population(self):
        code, out, _ = run_cli(["population", "--frames", "10"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["estimated_bees"], 20000)

    def test_cli_syrup(self):
        code, out, _ = run_cli(["syrup", "--ratio", "2:1", "--sugar-kg", "10"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["water_litres"], 5.0)

    def test_cli_hive_preset(self):
        code, out, _ = run_cli(["hive", "--preset", "langstroth_deep_10"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["frames_that_fit"], 10)

    def test_cli_hive_missing_dims(self):
        code, _, err = run_cli(["hive", "--length-cm", "50"])
        self.assertEqual(code, 2)
        self.assertIn("error", err)

    def test_cli_winter(self):
        code, out, _ = run_cli(["winter", "--current-stores-kg", "8"])
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["deficit_kg"], 12.0)

    def test_cli_brood(self):
        code, out, _ = run_cli(["brood", "--egg-laid", "2026-04-01"])
        self.assertEqual(json.loads(out)["emergence_date"], "2026-04-22")

    def test_cli_invalid_value(self):
        code, _, err = run_cli(["population", "--frames", "-3"])
        self.assertEqual(code, 2)
        self.assertIn("error", err)


if __name__ == "__main__":
    unittest.main()
