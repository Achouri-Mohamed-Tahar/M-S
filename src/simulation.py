from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from typing import Dict, Optional, Union

import rasterio

from .data_handling import cumulative_population_for_radii
from .models import DEFAULT_DAMAGE_FACTORS, compute_effect_radii_km


@dataclass(frozen=True)
class SimulationInput:
    yield_value: float
    yield_unit: str
    latitude: float
    longitude: float
    altitude_m: float = 0.0


@dataclass
class SimulationResult:
    input_parameters: Dict[str, Union[float, str]]
    effect_radii_km: Dict[str, float]
    population_by_effect: Dict[str, float]
    population_by_ring: Dict[str, float]
    casualties_by_ring: Dict[str, float]
    total_affected_population: float
    total_estimated_casualties: float


def run_simulation(
    sim_input: SimulationInput,
    population_raster_path: str,
    value_mode: str = "count",
    damage_factors: Optional[Dict[str, float]] = None,
) -> SimulationResult:
    factors = dict(DEFAULT_DAMAGE_FACTORS)
    if damage_factors:
        factors.update(damage_factors)

    effect_radii = compute_effect_radii_km(
        yield_value=sim_input.yield_value,
        yield_unit=sim_input.yield_unit,
        altitude_m=sim_input.altitude_m,
    )

    ordered_effects = [
        "fireball",
        "blast_20psi",
        "blast_5psi",
        "blast_1psi",
        "thermal",
    ]

    with rasterio.open(population_raster_path) as dataset:
        cumulative_by_radius = cumulative_population_for_radii(
            dataset=dataset,
            center_lat=sim_input.latitude,
            center_lon=sim_input.longitude,
            radii_km=[effect_radii[name] for name in ordered_effects],
            value_mode=value_mode,
        )

    population_by_effect = {
        effect_name: cumulative_by_radius.get(effect_radii[effect_name], 0.0)
        for effect_name in ordered_effects
    }

    ring_specs = [
        ("fireball_ring", effect_radii["fireball"], factors["fireball_ring"]),
        ("blast_20psi_ring", effect_radii["blast_20psi"], factors["blast_20psi_ring"]),
        ("blast_5psi_ring", effect_radii["blast_5psi"], factors["blast_5psi_ring"]),
        ("blast_1psi_ring", effect_radii["blast_1psi"], factors["blast_1psi_ring"]),
        ("thermal_ring", effect_radii["thermal"], factors["thermal_ring"]),
    ]
    ring_specs_sorted = sorted(ring_specs, key=lambda item: item[1])

    population_by_ring: Dict[str, float] = {}
    casualties_by_ring: Dict[str, float] = {}

    previous_cumulative_population = 0.0
    for ring_name, radius_km, damage_factor in ring_specs_sorted:
        current_cumulative_population = cumulative_by_radius.get(radius_km, 0.0)
        ring_population = max(current_cumulative_population - previous_cumulative_population, 0.0)

        population_by_ring[ring_name] = ring_population
        casualties_by_ring[ring_name] = ring_population * damage_factor

        previous_cumulative_population = max(previous_cumulative_population, current_cumulative_population)

    total_affected_population = max(population_by_effect.values(), default=0.0)
    total_estimated_casualties = sum(casualties_by_ring.values())

    return SimulationResult(
        input_parameters={
            "yield_value": sim_input.yield_value,
            "yield_unit": sim_input.yield_unit,
            "latitude": sim_input.latitude,
            "longitude": sim_input.longitude,
            "altitude_m": sim_input.altitude_m,
            "value_mode": value_mode,
        },
        effect_radii_km=effect_radii,
        population_by_effect=population_by_effect,
        population_by_ring=population_by_ring,
        casualties_by_ring=casualties_by_ring,
        total_affected_population=total_affected_population,
        total_estimated_casualties=total_estimated_casualties,
    )


def save_result_json(result: SimulationResult, output_path: str) -> None:
    payload = asdict(result)
    with open(output_path, "w", encoding="utf-8") as file_handle:
        json.dump(payload, file_handle, indent=2)
