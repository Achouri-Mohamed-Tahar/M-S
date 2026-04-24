from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Dict

KT_PER_MT = 1000.0

BLAST_EXPONENT = 1.0 / 3.0
FIREBALL_EXPONENT = 0.40
THERMAL_EXPONENT = 0.41

BLAST_ZONE_COEFFICIENTS_KM = {
    "blast_1psi": 1.20,
    "blast_5psi": 0.72,
    "blast_20psi": 0.42,
}
FIREBALL_COEFFICIENT_KM = 0.16
THERMAL_COEFFICIENT_KM = 1.35

DEFAULT_DAMAGE_FACTORS = {
    "fireball_ring": 0.98,
    "blast_20psi_ring": 0.65,
    "blast_5psi_ring": 0.25,
    "blast_1psi_ring": 0.08,
    "thermal_ring": 0.03,
}


@dataclass(frozen=True)
class YieldInput:
    value: float
    unit: str = "kt"


def convert_yield_to_kt(yield_value: float, unit: str = "kt") -> float:
    unit_lower = unit.lower().strip()
    if yield_value <= 0:
        raise ValueError("yield_value must be positive.")
    if unit_lower == "kt":
        return float(yield_value)
    if unit_lower == "mt":
        return float(yield_value) * KT_PER_MT
    raise ValueError("yield unit must be 'kt' or 'mt'.")


def altitude_attenuation_factor(altitude_m: float, decay_scale_m: float = 1800.0) -> float:
    altitude_m = max(0.0, float(altitude_m))
    return math.exp(-altitude_m / decay_scale_m)


def scaled_radius_km(yield_kt: float, coefficient_km: float, exponent: float) -> float:
    return float(coefficient_km * (yield_kt ** exponent))


def compute_effect_radii_km(
    yield_value: float,
    yield_unit: str = "kt",
    altitude_m: float = 0.0,
) -> Dict[str, float]:
    yield_kt = convert_yield_to_kt(yield_value, yield_unit)
    blast_factor = altitude_attenuation_factor(altitude_m)

    blast_radii = {
        zone_name: scaled_radius_km(yield_kt, coefficient, BLAST_EXPONENT) * blast_factor
        for zone_name, coefficient in BLAST_ZONE_COEFFICIENTS_KM.items()
    }

    fireball_radius = scaled_radius_km(yield_kt, FIREBALL_COEFFICIENT_KM, FIREBALL_EXPONENT)
    thermal_radius = scaled_radius_km(yield_kt, THERMAL_COEFFICIENT_KM, THERMAL_EXPONENT)

    return {
        "fireball": fireball_radius,
        "blast_20psi": blast_radii["blast_20psi"],
        "blast_5psi": blast_radii["blast_5psi"],
        "blast_1psi": blast_radii["blast_1psi"],
        "thermal": thermal_radius,
    }
