"""Command-line interface for BeekeepingForgeKit."""
from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict

from . import core


def build_parser():
    parser = argparse.ArgumentParser(
        prog="beekeepingforgekit",
        description="Beekeeping calculators: population, honey, syrup, hive volume, winter feed.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("population", help="estimate bees from frames covered")
    p.add_argument("--frames", type=float, required=True)
    p.add_argument("--coverage", type=float, default=1.0)
    p.add_argument("--bees-per-frame", type=float, default=2000)

    p = sub.add_parser("honey", help="honey yield and harvestable amount")
    p.add_argument("--frames", type=float, required=True)
    p.add_argument("--kg-per-frame", type=float, default=2.5)
    p.add_argument("--capped-ratio", type=float, default=1.0)
    p.add_argument("--climate", default="temperate", choices=sorted(core.WINTER_RESERVE_KG))
    p.add_argument("--colonies", type=float, default=1)

    p = sub.add_parser("syrup", help="sugar syrup recipe (1:1 spring, 2:1 autumn)")
    p.add_argument("--ratio", default="1:1")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument("--sugar-kg", type=float)
    group.add_argument("--water-litres", type=float)
    group.add_argument("--total-mass-kg", type=float)

    p = sub.add_parser("hive", help="box volume and frame capacity")
    p.add_argument("--preset", choices=sorted(core.BOX_PRESETS))
    p.add_argument("--length-cm", type=float)
    p.add_argument("--width-cm", type=float)
    p.add_argument("--height-cm", type=float)
    p.add_argument("--frame-spacing-cm", type=float, default=3.5)

    p = sub.add_parser("winter", help="winter feed plan")
    p.add_argument("--colonies", type=float, default=1)
    p.add_argument("--months", type=float, default=5)
    p.add_argument("--kg-per-colony-per-month", type=float, default=2.5)
    p.add_argument("--current-stores-kg", type=float, default=0.0)
    p.add_argument("--climate", default="temperate", choices=sorted(core.WINTER_RESERVE_KG))
    p.add_argument("--ratio", default="2:1")

    p = sub.add_parser("varroa", help="varroa load from a bee sample")
    p.add_argument("--mites", type=float, required=True)
    p.add_argument("--bees-sampled", type=float, default=300)

    p = sub.add_parser("brood", help="emergence date from egg-laying date")
    p.add_argument("--egg-laid", required=True, help="ISO date, e.g. 2026-04-01")
    p.add_argument("--caste", default="worker", choices=sorted(core.BROOD_CYCLE_DAYS))
    return parser


def run(args):
    if args.command == "population":
        bees = core.estimate_population(args.frames, args.coverage, args.bees_per_frame)
        return {"estimated_bees": bees, "strength": core.colony_strength_label(bees)}
    if args.command == "honey":
        total = core.honey_from_frames(args.frames, args.kg_per_frame, args.capped_ratio)
        result = core.harvestable_honey(total, climate=args.climate, colonies=args.colonies)
        result["estimated_honey_kg"] = total
        return result
    if args.command == "syrup":
        if args.sugar_kg is not None:
            recipe = core.syrup_from_sugar(args.sugar_kg, args.ratio)
        elif args.water_litres is not None:
            recipe = core.syrup_from_water(args.water_litres, args.ratio)
        else:
            recipe = core.syrup_for_total_mass(args.total_mass_kg, args.ratio)
        return asdict(recipe)
    if args.command == "hive":
        if args.preset:
            info = core.box_preset(args.preset)
            width = info["inner_width_cm"]
        else:
            if None in (args.length_cm, args.width_cm, args.height_cm):
                raise ValueError("hive needs --preset or all of --length-cm/--width-cm/--height-cm")
            info = {"volume_litres": core.hive_volume_litres(
                args.length_cm, args.width_cm, args.height_cm)}
            width = args.width_cm
        info["frames_that_fit"] = core.frames_that_fit(width, args.frame_spacing_cm)
        return info
    if args.command == "winter":
        return core.winter_feed_plan(
            colonies=args.colonies, months=args.months,
            kg_per_colony_per_month=args.kg_per_colony_per_month,
            current_stores_kg=args.current_stores_kg,
            climate=args.climate, syrup_ratio=args.ratio)
    if args.command == "varroa":
        return core.varroa_load(args.mites, args.bees_sampled)
    if args.command == "brood":
        return {"caste": args.caste,
                "emergence_date": core.emergence_date(args.egg_laid, args.caste).isoformat()}
    raise ValueError(f"unknown command {args.command}")


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = run(args)
    except (ValueError, TypeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
