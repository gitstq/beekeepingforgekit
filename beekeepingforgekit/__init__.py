"""BeekeepingForgeKit: zero-dependency beekeeping calculators."""
from .core import (
    BOX_PRESETS,
    BROOD_CYCLE_DAYS,
    WINTER_RESERVE_KG,
    SyrupRecipe,
    box_preset,
    colony_strength_label,
    emergence_date,
    estimate_population,
    frames_for_population,
    frames_that_fit,
    harvestable_honey,
    hive_volume_litres,
    honey_from_frames,
    honey_moisture_from_brix,
    syrup_for_total_mass,
    syrup_from_sugar,
    syrup_from_water,
    varroa_load,
    winter_feed_plan,
    winter_reserve_kg,
)

__version__ = "0.1.0"
__all__ = [name for name in dir() if not name.startswith("_")]
