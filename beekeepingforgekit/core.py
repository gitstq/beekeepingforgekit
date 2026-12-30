"""Core calculations for BeekeepingForgeKit.

All figures are planning estimates, not veterinary or apiary advice.
Assumptions are explicit parameters so beekeepers can calibrate them
to their hive type, bee race, climate and local forage.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta

# Langstroth-style box presets: (inner_length_cm, inner_width_cm, height_cm, standard_frames)
BOX_PRESETS = {
    "langstroth_deep_10": (46.5, 37.5, 24.4, 10),
    "langstroth_medium_10": (46.5, 37.5, 16.8, 10),
    "langstroth_shallow_10": (46.5, 37.5, 14.4, 10),
    "langstroth_deep_8": (46.5, 31.4, 24.4, 8),
    "nuc_5": (46.5, 19.0, 24.4, 5),
}

# Typical winter stores target per colony (kg of honey), by climate severity.
WINTER_RESERVE_KG = {"mild": 15.0, "temperate": 20.0, "cold": 25.0, "severe": 30.0}

# Days from egg laid to adult emergence (typical values).
BROOD_CYCLE_DAYS = {"queen": 16, "worker": 21, "drone": 24}


def _positive(name, value, allow_zero=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{name} must be a number")
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    if value < 0 or (value == 0 and not allow_zero):
        raise ValueError(f"{name} must be {'non-negative' if allow_zero else 'positive'}")
    return float(value)


def _ratio_factor(ratio):
    """Return sugar:water factor for '1:1', '2:1' or a positive number."""
    if isinstance(ratio, str):
        parts = ratio.strip().split(":")
        if len(parts) != 2:
            raise ValueError("ratio must look like '1:1' or '2:1'")
        try:
            sugar, water = float(parts[0]), float(parts[1])
        except ValueError:
            raise ValueError("ratio must look like '1:1' or '2:1'") from None
        _positive("ratio sugar part", sugar)
        _positive("ratio water part", water)
        return sugar / water
    return _positive("ratio", ratio)


@dataclass(frozen=True)
class SyrupRecipe:
    sugar_kg: float
    water_kg: float
    water_litres: float
    total_mass_kg: float
    sugar_fraction: float  # by mass


def estimate_population(frames_covered, coverage=1.0, bees_per_frame=2000):
    """Estimate adult bees from frames covered by bees.

    ``coverage`` is the average fraction of each frame actually covered
    (0..1). A fully covered deep Langstroth frame holds roughly
    1500-2500 bees depending on how tightly they cluster; calibrate
    ``bees_per_frame`` for medium/shallow frames.
    """
    frames = _positive("frames_covered", frames_covered, allow_zero=True)
    cov = _positive("coverage", coverage, allow_zero=True)
    if cov > 1:
        raise ValueError("coverage must be between 0 and 1")
    per = _positive("bees_per_frame", bees_per_frame)
    return int(round(frames * cov * per))


def frames_for_population(bees, coverage=1.0, bees_per_frame=2000):
    """Frames needed to house ``bees`` adults at the given coverage."""
    count = _positive("bees", bees, allow_zero=True)
    cov = _positive("coverage", coverage)
    if cov > 1:
        raise ValueError("coverage must be between 0 and 1")
    per = _positive("bees_per_frame", bees_per_frame)
    return count / (cov * per)


def colony_strength_label(bees):
    """Rough strength label for a colony's adult population."""
    count = _positive("bees", bees, allow_zero=True)
    if count < 5000:
        return "very_weak"
    if count < 15000:
        return "weak"
    if count < 30000:
        return "moderate"
    if count < 50000:
        return "strong"
    return "very_strong"


def honey_from_frames(frames, kg_per_frame=2.5, capped_ratio=1.0):
    """Estimate capped honey (kg) on ``frames`` honey frames."""
    count = _positive("frames", frames, allow_zero=True)
    per = _positive("kg_per_frame", kg_per_frame)
    capped = _positive("capped_ratio", capped_ratio, allow_zero=True)
    if capped > 1:
        raise ValueError("capped_ratio must be between 0 and 1")
    return count * per * capped


def winter_reserve_kg(climate="temperate", colonies=1):
    """Recommended winter stores (kg) for ``colonies`` in ``climate``."""
    key = str(climate).strip().lower()
    if key not in WINTER_RESERVE_KG:
        raise ValueError(f"climate must be one of {sorted(WINTER_RESERVE_KG)}")
    count = _positive("colonies", colonies)
    return WINTER_RESERVE_KG[key] * count


def harvestable_honey(total_kg, reserve_kg=None, climate="temperate", colonies=1):
    """Honey that can be taken while leaving the reserve in the hive.

    Returns a dict; ``harvestable_kg`` is never negative and
    ``shortfall_kg`` shows how far stores fall below the reserve.
    """
    total = _positive("total_kg", total_kg, allow_zero=True)
    reserve = (
        winter_reserve_kg(climate, colonies)
        if reserve_kg is None
        else _positive("reserve_kg", reserve_kg, allow_zero=True)
    )
    return {
        "total_kg": total,
        "reserve_kg": reserve,
        "harvestable_kg": max(0.0, total - reserve),
        "shortfall_kg": max(0.0, reserve - total),
    }


def syrup_from_sugar(sugar_kg, ratio="1:1"):
    """Syrup recipe starting from a mass of sugar (ratio by mass)."""
    sugar = _positive("sugar_kg", sugar_kg)
    factor = _ratio_factor(ratio)
    water = sugar / factor
    return SyrupRecipe(sugar, water, water, sugar + water, sugar / (sugar + water))


def syrup_from_water(water_litres, ratio="1:1"):
    """Syrup recipe starting from a volume of water (1 L ~ 1 kg)."""
    water = _positive("water_litres", water_litres)
    factor = _ratio_factor(ratio)
    sugar = water * factor
    return SyrupRecipe(sugar, water, water, sugar + water, sugar / (sugar + water))


def syrup_for_total_mass(total_mass_kg, ratio="2:1"):
    """Syrup recipe for a target total mass of finished syrup."""
    total = _positive("total_mass_kg", total_mass_kg)
    factor = _ratio_factor(ratio)
    sugar = total * factor / (factor + 1.0)
    water = total - sugar
    return SyrupRecipe(sugar, water, water, total, sugar / total)


def hive_volume_litres(length_cm, width_cm, height_cm):
    """Internal box volume in litres from inner dimensions in cm."""
    length = _positive("length_cm", length_cm)
    width = _positive("width_cm", width_cm)
    height = _positive("height_cm", height_cm)
    return length * width * height / 1000.0


def box_preset(name):
    """Return preset info dict for a named box type."""
    key = str(name).strip().lower()
    if key not in BOX_PRESETS:
        raise ValueError(f"unknown box preset; choose from {sorted(BOX_PRESETS)}")
    length, width, height, frames = BOX_PRESETS[key]
    return {
        "name": key,
        "inner_length_cm": length,
        "inner_width_cm": width,
        "height_cm": height,
        "standard_frames": frames,
        "volume_litres": hive_volume_litres(length, width, height),
    }


def frames_that_fit(inner_width_cm, frame_spacing_cm=3.5, end_clearance_cm=0.0):
    """How many frames fit across an inner width at a given spacing."""
    width = _positive("inner_width_cm", inner_width_cm)
    spacing = _positive("frame_spacing_cm", frame_spacing_cm)
    clearance = _positive("end_clearance_cm", end_clearance_cm, allow_zero=True)
    usable = width - clearance
    if usable < spacing:
        return 0
    return int(usable // spacing)


def winter_feed_plan(colonies=1, months=5, kg_per_colony_per_month=2.5,
                     current_stores_kg=0.0, climate="temperate",
                     syrup_ratio="2:1", conversion_efficiency=0.8):
    """Estimate winter feed: stores needed, deficit and syrup to make.

    Need is the larger of the climate reserve target and the expected
    consumption over ``months``. ``conversion_efficiency`` is the share
    of fed sugar that ends up as stored food (the rest is metabolised
    or lost), so required sugar is inflated accordingly.
    """
    count = _positive("colonies", colonies)
    duration = _positive("months", months)
    monthly = _positive("kg_per_colony_per_month", kg_per_colony_per_month)
    stores = _positive("current_stores_kg", current_stores_kg, allow_zero=True)
    efficiency = _positive("conversion_efficiency", conversion_efficiency)
    if efficiency > 1:
        raise ValueError("conversion_efficiency must be between 0 and 1")
    reserve = winter_reserve_kg(climate, count)
    consumption = count * duration * monthly
    needed = max(reserve, consumption)
    deficit = max(0.0, needed - stores)
    sugar = deficit / efficiency if deficit else 0.0
    recipe = syrup_from_sugar(sugar, syrup_ratio) if sugar else SyrupRecipe(0.0, 0.0, 0.0, 0.0, 0.0)
    return {
        "colonies": count,
        "reserve_target_kg": reserve,
        "expected_consumption_kg": consumption,
        "stores_needed_kg": needed,
        "current_stores_kg": stores,
        "deficit_kg": deficit,
        "sugar_kg": sugar,
        "water_litres": recipe.water_litres,
        "syrup_total_mass_kg": recipe.total_mass_kg,
    }


def varroa_load(mites_counted, bees_sampled=300):
    """Varroa infestation percentage from an alcohol-wash style sample."""
    mites = _positive("mites_counted", mites_counted, allow_zero=True)
    bees = _positive("bees_sampled", bees_sampled)
    percent = mites / bees * 100.0
    if percent < 1:
        level = "low"
    elif percent < 3:
        level = "moderate"
    else:
        level = "high"
    return {"mites": mites, "bees_sampled": bees, "percent": percent, "level": level}


def emergence_date(egg_laid, caste="worker"):
    """Date an egg laid on ``egg_laid`` (date or ISO string) emerges."""
    key = str(caste).strip().lower()
    if key not in BROOD_CYCLE_DAYS:
        raise ValueError(f"caste must be one of {sorted(BROOD_CYCLE_DAYS)}")
    if isinstance(egg_laid, str):
        start = date.fromisoformat(egg_laid.strip())
    elif isinstance(egg_laid, date):
        start = egg_laid
    else:
        raise TypeError("egg_laid must be a date or ISO date string")
    return start + timedelta(days=BROOD_CYCLE_DAYS[key])


def honey_moisture_from_brix(brix):
    """Rough honey moisture % from refractometer Brix (approx. 100-Brix*1.16... ).

    Uses the common linear approximation moisture ~= 100 - 1.16 * Brix,
    clamped to a sane 10-30% range; verify with a honey refractometer.
    """
    value = _positive("brix", brix)
    if value > 100:
        raise ValueError("brix must not exceed 100")
    return max(10.0, min(30.0, 100.0 - 1.16 * value))
