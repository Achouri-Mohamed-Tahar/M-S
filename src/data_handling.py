from __future__ import annotations

import math
from typing import Dict, Iterable, Literal, Tuple

import numpy as np
import rasterio
from rasterio.errors import WindowError
from rasterio.windows import Window, from_bounds

ValueMode = Literal["count", "density"]


def haversine_km(lat1: float, lon1: float, lat2: np.ndarray, lon2: np.ndarray) -> np.ndarray:
    earth_radius_km = 6371.0088

    lat1_rad = np.radians(lat1)
    lon1_rad = np.radians(lon1)
    lat2_rad = np.radians(lat2)
    lon2_rad = np.radians(lon2)

    delta_lat = lat2_rad - lat1_rad
    delta_lon = lon2_rad - lon1_rad

    a = (
        np.sin(delta_lat / 2.0) ** 2
        + np.cos(lat1_rad) * np.cos(lat2_rad) * np.sin(delta_lon / 2.0) ** 2
    )
    c = 2.0 * np.arctan2(np.sqrt(a), np.sqrt(1.0 - a))
    return earth_radius_km * c


def geographic_bbox(center_lat: float, center_lon: float, radius_km: float) -> Tuple[float, float, float, float]:
    lat_degree_km = 111.32
    lon_degree_km = 111.32 * max(math.cos(math.radians(center_lat)), 1e-6)

    d_lat = radius_km / lat_degree_km
    d_lon = radius_km / lon_degree_km

    left = center_lon - d_lon
    right = center_lon + d_lon
    bottom = center_lat - d_lat
    top = center_lat + d_lat
    return left, bottom, right, top


def _window_from_radius(
    dataset: rasterio.io.DatasetReader,
    center_lat: float,
    center_lon: float,
    radius_km: float,
) -> Window:
    left, bottom, right, top = geographic_bbox(center_lat, center_lon, radius_km)
    raw_window = from_bounds(left, bottom, right, top, dataset.transform)

    full_window = Window(0, 0, dataset.width, dataset.height)
    try:
        clipped_window = raw_window.intersection(full_window)
    except WindowError:
        return Window(0, 0, 0, 0)
    clipped_window = clipped_window.round_offsets().round_lengths()
    return clipped_window


def _pixel_area_km2(latitudes_deg: np.ndarray, transform: rasterio.Affine) -> np.ndarray:
    cell_height_deg = abs(transform.e)
    cell_width_deg = abs(transform.a)

    km_per_deg_lat = 111.32
    km_per_deg_lon = 111.32 * np.cos(np.radians(latitudes_deg))

    return (cell_height_deg * km_per_deg_lat) * (cell_width_deg * np.maximum(km_per_deg_lon, 0.0))


def sum_population_within_radius(
    dataset: rasterio.io.DatasetReader,
    center_lat: float,
    center_lon: float,
    radius_km: float,
    value_mode: ValueMode = "count",
) -> float:
    if radius_km <= 0:
        return 0.0

    window = _window_from_radius(dataset, center_lat, center_lon, radius_km)
    if window.width <= 0 or window.height <= 0:
        return 0.0

    data = dataset.read(1, window=window, masked=True)
    if data.size == 0:
        return 0.0

    window_transform = dataset.window_transform(window)
    rows, cols = np.indices(data.shape)
    xs, ys = rasterio.transform.xy(window_transform, rows.ravel(), cols.ravel(), offset="center")
    longitudes = np.asarray(xs, dtype=float).reshape(data.shape)
    latitudes = np.asarray(ys, dtype=float).reshape(data.shape)

    distances = haversine_km(center_lat, center_lon, latitudes, longitudes)
    mask = distances <= radius_km

    values = data.filled(0.0).astype(float)
    if value_mode == "density":
        values = values * _pixel_area_km2(latitudes, window_transform)

    return float(np.sum(values[mask]))


def cumulative_population_for_radii(
    dataset: rasterio.io.DatasetReader,
    center_lat: float,
    center_lon: float,
    radii_km: Iterable[float],
    value_mode: ValueMode = "count",
) -> Dict[float, float]:
    unique_sorted_radii = sorted({float(r) for r in radii_km if r > 0})
    return {
        radius: sum_population_within_radius(
            dataset=dataset,
            center_lat=center_lat,
            center_lon=center_lon,
            radius_km=radius,
            value_mode=value_mode,
        )
        for radius in unique_sorted_radii
    }
