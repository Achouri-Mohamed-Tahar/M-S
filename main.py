from __future__ import annotations

import argparse
import os

from src.simulation import SimulationInput, run_simulation, save_result_json
from src.visualization import export_folium_zone_map, plot_population_and_zones


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Academic simulation of human impact zones using yield, altitude, and population raster data."
    )
    parser.add_argument("--yield-value", type=float, required=True, help="Explosive yield value.")
    parser.add_argument(
        "--yield-unit",
        type=str,
        default="kt",
        choices=["kt", "mt"],
        help="Yield unit: kt (kiloton) or mt (megaton).",
    )
    parser.add_argument("--latitude", type=float, required=True, help="Detonation latitude.")
    parser.add_argument("--longitude", type=float, required=True, help="Detonation longitude.")
    parser.add_argument("--altitude-m", type=float, default=0.0, help="Detonation altitude in meters.")
    parser.add_argument(
        "--population-raster",
        type=str,
        required=True,
        help="Path to GeoTIFF population raster.",
    )
    parser.add_argument(
        "--value-mode",
        type=str,
        default="count",
        choices=["count", "density"],
        help="Interpret raster values as people per cell (count) or people per km^2 (density).",
    )
    parser.add_argument("--out-dir", type=str, default="outputs", help="Output directory path.")
    parser.add_argument(
        "--save-folium",
        action="store_true",
        help="Create optional interactive HTML map with zone circles.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if not (-90.0 <= args.latitude <= 90.0):
        parser.error("--latitude must be between -90 and 90.")
    if not (-180.0 <= args.longitude <= 180.0):
        parser.error("--longitude must be between -180 and 180.")

    simulation_input = SimulationInput(
        yield_value=args.yield_value,
        yield_unit=args.yield_unit,
        latitude=args.latitude,
        longitude=args.longitude,
        altitude_m=args.altitude_m,
    )

    result = run_simulation(
        sim_input=simulation_input,
        population_raster_path=args.population_raster,
        value_mode=args.value_mode,
    )

    os.makedirs(args.out_dir, exist_ok=True)

    json_output_path = os.path.join(args.out_dir, "simulation_result.json")
    save_result_json(result, json_output_path)

    map_output_path = os.path.join(args.out_dir, "impact_map.png")
    map_created = False
    try:
        plot_population_and_zones(result, args.population_raster, map_output_path)
        map_created = True
    except ValueError as exc:
        print(f"Static map skipped: {exc}")

    if args.save_folium:
        folium_output_path = os.path.join(args.out_dir, "impact_map.html")
        html_created = export_folium_zone_map(result, folium_output_path)
        if not html_created:
            print("folium is not installed, skipping interactive map.")

    print("Simulation complete")
    print(f"Total affected population: {result.total_affected_population:,.0f}")
    print(f"Estimated casualties: {result.total_estimated_casualties:,.0f}")
    print(f"Saved JSON: {json_output_path}")
    if map_created:
        print(f"Saved static map: {map_output_path}")


if __name__ == "__main__":
    main()
