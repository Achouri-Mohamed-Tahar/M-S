from __future__ import annotations

import math
import os
from typing import Tuple

import matplotlib.pyplot as plt
import numpy as np
import rasterio
from rasterio.errors import WindowError
from rasterio.windows import Window, from_bounds

from .data_handling import geographic_bbox
from .simulation import SimulationResult


def _plot_window(
    dataset: rasterio.io.DatasetReader,
    center_lat: float,
    center_lon: float,
    radius_km: float,
) -> Window:
    left, bottom, right, top = geographic_bbox(center_lat, center_lon, radius_km)
    raw_window = from_bounds(left, bottom, right, top, dataset.transform)
    full_window = Window(0, 0, dataset.width, dataset.height)
    try:
        clipped = raw_window.intersection(full_window)
    except WindowError:
        return Window(0, 0, 0, 0)
    return clipped.round_offsets().round_lengths()


def circle_lonlat(
    center_lat: float,
    center_lon: float,
    radius_km: float,
    points: int = 220,
) -> Tuple[np.ndarray, np.ndarray]:
    angles = np.linspace(0.0, 2.0 * np.pi, points)

    d_lat = radius_km / 111.32
    d_lon = radius_km / (111.32 * max(math.cos(math.radians(center_lat)), 1e-6))

    latitudes = center_lat + d_lat * np.sin(angles)
    longitudes = center_lon + d_lon * np.cos(angles)
    return longitudes, latitudes


def plot_population_and_zones(
    result: SimulationResult,
    population_raster_path: str,
    output_path: str,
) -> str:
    center_lat = float(result.input_parameters["latitude"])
    center_lon = float(result.input_parameters["longitude"])
    max_radius_km = max(result.effect_radii_km.values()) * 1.3

    with rasterio.open(population_raster_path) as dataset:
        window = _plot_window(dataset, center_lat, center_lon, max(max_radius_km, 5.0))
        if window.width <= 0 or window.height <= 0:
            raise ValueError("No overlapping raster area found for the requested location.")

        raster_values = dataset.read(1, window=window, masked=True).filled(0.0).astype(float)
        raster_values = np.clip(raster_values, a_min=0.0, a_max=None)
        display_values = np.log1p(raster_values)

        left, bottom, right, top = rasterio.windows.bounds(window, dataset.transform)

    figure, axis = plt.subplots(figsize=(10, 8))

    vmax = np.percentile(display_values, 99.0) if display_values.size else 1.0
    axis.imshow(
        display_values,
        extent=(left, right, bottom, top),
        cmap="YlOrRd",
        origin="upper",
        vmin=0.0,
        vmax=max(vmax, 1.0),
    )

    zone_styles = {
        "thermal": {"color": "#c1121f", "linewidth": 2.4},
        "blast_1psi": {"color": "#e85d04", "linewidth": 2.0},
        "blast_5psi": {"color": "#f48c06", "linewidth": 1.8},
        "blast_20psi": {"color": "#faa307", "linewidth": 1.8},
        "fireball": {"color": "#ffba08", "linewidth": 1.8},
    }

    for zone_name in ["thermal", "blast_1psi", "blast_5psi", "blast_20psi", "fireball"]:
        radius_km = result.effect_radii_km[zone_name]
        lon_points, lat_points = circle_lonlat(center_lat, center_lon, radius_km)

        label_text = f"{zone_name}: {radius_km:.2f} km"
        axis.plot(
            lon_points,
            lat_points,
            label=label_text,
            color=zone_styles[zone_name]["color"],
            linewidth=zone_styles[zone_name]["linewidth"],
        )

    axis.scatter(center_lon, center_lat, color="black", s=24, marker="x", label="Detonation point")
    axis.set_title("Population Exposure Map with Simulated Impact Zones")
    axis.set_xlabel("Longitude")
    axis.set_ylabel("Latitude")
    axis.legend(loc="upper right", framealpha=0.95)

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    figure.tight_layout()
    figure.savefig(output_path, dpi=220)
    plt.close(figure)

    return output_path


def export_folium_zone_map(result: SimulationResult, output_html_path: str) -> bool:
    try:
        import folium
    except ImportError:
        return False

    center_lat = float(result.input_parameters["latitude"])
    center_lon = float(result.input_parameters["longitude"])

    folium_map = folium.Map(location=[center_lat, center_lon], zoom_start=8, tiles="CartoDB positron")

    zone_colors = {
        "thermal": "#c1121f",
        "blast_1psi": "#e85d04",
        "blast_5psi": "#f48c06",
        "blast_20psi": "#faa307",
        "fireball": "#ffba08",
    }

    for zone_name in ["thermal", "blast_1psi", "blast_5psi", "blast_20psi", "fireball"]:
        radius_m = result.effect_radii_km[zone_name] * 1000.0
        folium.Circle(
            location=[center_lat, center_lon],
            radius=radius_m,
            color=zone_colors[zone_name],
            fill=False,
            weight=2,
            tooltip=f"{zone_name}: {radius_m / 1000.0:.2f} km",
        ).add_to(folium_map)

    folium.Marker(
        location=[center_lat, center_lon],
        tooltip="Detonation point",
        icon=folium.Icon(color="black", icon="info-sign"),
    ).add_to(folium_map)

    os.makedirs(os.path.dirname(output_html_path) or ".", exist_ok=True)
    folium_map.save(output_html_path)
    return True
