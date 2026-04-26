from __future__ import annotations

from concurrent.futures import Future, ThreadPoolExecutor
import csv
from dataclasses import dataclass
import os
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import numpy as np
import rasterio
from rasterio.errors import WindowError
from rasterio.windows import Window, from_bounds

from .data_handling import geographic_bbox
from .simulation import SimulationInput, SimulationResult, run_simulation, save_result_json
from .visualization import circle_lonlat

ZONE_ORDER = ["fireball", "blast_20psi", "blast_5psi", "blast_1psi", "thermal"]

ZONE_LABELS = {
    "fireball": "Fireball",
    "blast_20psi": "Blast 20 psi",
    "blast_5psi": "Blast 5 psi",
    "blast_1psi": "Blast 1 psi",
    "thermal": "Thermal",
}

ZONE_TO_RING = {
    "fireball": "fireball_ring",
    "blast_20psi": "blast_20psi_ring",
    "blast_5psi": "blast_5psi_ring",
    "blast_1psi": "blast_1psi_ring",
    "thermal": "thermal_ring",
}

ZONE_COLORS = {
    "fireball": "#ffba08",
    "blast_20psi": "#faa307",
    "blast_5psi": "#f48c06",
    "blast_1psi": "#e85d04",
    "thermal": "#c1121f",
}


@dataclass(frozen=True)
class ValidatedInputs:
    simulation_input: SimulationInput
    population_raster_path: str
    value_mode: str


@dataclass
class VisualizationContext:
    result: SimulationResult
    display_values: np.ndarray
    extent: tuple[float, float, float, float]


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
    return clipped_window.round_offsets().round_lengths()


def _build_visualization_context(
    simulation_input: SimulationInput,
    population_raster_path: str,
    value_mode: str,
) -> VisualizationContext:
    result = run_simulation(
        sim_input=simulation_input,
        population_raster_path=population_raster_path,
        value_mode=value_mode,
    )

    max_radius_km = max(result.effect_radii_km.values()) * 1.3
    center_lat = float(result.input_parameters["latitude"])
    center_lon = float(result.input_parameters["longitude"])

    with rasterio.open(population_raster_path) as dataset:
        window = _window_from_radius(dataset, center_lat, center_lon, max(max_radius_km, 5.0))
        if window.width <= 0 or window.height <= 0:
            raise ValueError("No overlapping raster area found for this location.")

        raster_values = dataset.read(1, window=window, masked=True).filled(0.0).astype(float)
        raster_values = np.clip(raster_values, a_min=0.0, a_max=None)
        display_values = np.log1p(raster_values)

        left, bottom, right, top = rasterio.windows.bounds(window, dataset.transform)

    return VisualizationContext(
        result=result,
        display_values=display_values,
        extent=(left, right, bottom, top),
    )


class SimulationGui(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Nuclear Impact Simulation GUI")
        self.geometry("1520x920")
        self.minsize(1280, 780)

        self.total_frames = 120
        self.frame_delay_ms = 80
        self.current_frame = 0
        self.is_animating = False

        self.executor = ThreadPoolExecutor(max_workers=1, thread_name_prefix="simulation-gui")
        self.worker_future: Future[VisualizationContext] | None = None

        self.context: VisualizationContext | None = None
        self.zone_lines: dict[str, Any] = {}
        self.timeline_lines: dict[str, Any] = {}
        self.timeline_marker: Any | None = None

        self.yield_value_var = tk.StringVar(value="20.0")
        self.yield_scale_var = tk.DoubleVar(value=20.0)
        self.yield_unit_var = tk.StringVar(value="kt")

        self.latitude_var = tk.StringVar(value="36.75")
        self.longitude_var = tk.StringVar(value="3.04")

        self.altitude_enabled_var = tk.BooleanVar(value=True)
        self.altitude_var = tk.StringVar(value="300.0")
        self.altitude_scale_var = tk.DoubleVar(value=300.0)

        self.population_raster_var = tk.StringVar(value=os.path.join("data", "population.tif"))
        self.value_mode_var = tk.StringVar(value="count")

        self.total_population_var = tk.StringVar(value="0")
        self.total_casualties_var = tk.StringVar(value="0")
        self.frame_label_var = tk.StringVar(value=f"Frame 0 / {self.total_frames}")
        self.progress_label_var = tk.StringVar(value="0.0%")
        self.status_var = tk.StringVar(value="Ready. Configure inputs and press Start / Run.")

        self.zone_visibility_vars = {
            zone: tk.BooleanVar(value=True)
            for zone in ZONE_ORDER
        }

        self._build_layout()
        self._setup_initial_plots()
        self._reset_table_values()

        self.yield_unit_var.trace_add("write", self._on_yield_unit_change)
        self.altitude_enabled_var.trace_add("write", self._on_altitude_toggle)

        self._on_yield_unit_change()
        self._on_altitude_toggle()
        self._refresh_control_states()

        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_layout(self) -> None:
        root_container = ttk.Panedwindow(self, orient=tk.HORIZONTAL)
        root_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_panel = ttk.Frame(root_container, padding=8)
        right_panel = ttk.Frame(root_container, padding=8)
        root_container.add(left_panel, weight=2)
        root_container.add(right_panel, weight=5)

        input_panel = ttk.LabelFrame(left_panel, text="Input Control Panel", padding=10)
        input_panel.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(input_panel, text="Bomb yield").grid(row=0, column=0, sticky="w")
        self.yield_entry = ttk.Entry(input_panel, textvariable=self.yield_value_var, width=12)
        self.yield_entry.grid(row=0, column=1, sticky="ew", padx=(8, 4))
        self.yield_entry.bind("<FocusOut>", self._sync_yield_from_entry)
        self.yield_entry.bind("<Return>", self._sync_yield_from_entry)

        self.yield_unit_combo = ttk.Combobox(
            input_panel,
            textvariable=self.yield_unit_var,
            values=["kt", "mt"],
            width=7,
            state="readonly",
        )
        self.yield_unit_combo.grid(row=0, column=2, sticky="ew")

        self.yield_scale = ttk.Scale(
            input_panel,
            variable=self.yield_scale_var,
            from_=0.1,
            to=50000.0,
            command=self._on_yield_scale_change,
        )
        self.yield_scale.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(6, 6))

        ttk.Label(input_panel, text="Latitude").grid(row=2, column=0, sticky="w")
        ttk.Entry(input_panel, textvariable=self.latitude_var, width=12).grid(
            row=2,
            column=1,
            columnspan=2,
            sticky="ew",
            padx=(8, 0),
            pady=(4, 0),
        )

        ttk.Label(input_panel, text="Longitude").grid(row=3, column=0, sticky="w")
        ttk.Entry(input_panel, textvariable=self.longitude_var, width=12).grid(
            row=3,
            column=1,
            columnspan=2,
            sticky="ew",
            padx=(8, 0),
            pady=(4, 0),
        )

        self.altitude_check = ttk.Checkbutton(
            input_panel,
            text="Use altitude",
            variable=self.altitude_enabled_var,
        )
        self.altitude_check.grid(row=4, column=0, sticky="w", pady=(8, 0))

        self.altitude_entry = ttk.Entry(input_panel, textvariable=self.altitude_var, width=12)
        self.altitude_entry.grid(row=4, column=1, columnspan=2, sticky="ew", padx=(8, 0), pady=(8, 0))
        self.altitude_entry.bind("<FocusOut>", self._sync_altitude_from_entry)
        self.altitude_entry.bind("<Return>", self._sync_altitude_from_entry)

        self.altitude_scale = ttk.Scale(
            input_panel,
            variable=self.altitude_scale_var,
            from_=0.0,
            to=50000.0,
            command=self._on_altitude_scale_change,
        )
        self.altitude_scale.grid(row=5, column=0, columnspan=3, sticky="ew", pady=(6, 4))

        ttk.Label(input_panel, text="Population raster").grid(row=6, column=0, sticky="w", pady=(4, 0))
        self.raster_entry = ttk.Entry(input_panel, textvariable=self.population_raster_var)
        self.raster_entry.grid(row=7, column=0, columnspan=2, sticky="ew", pady=(4, 0))
        ttk.Button(input_panel, text="Browse", command=self._browse_raster_file).grid(
            row=7,
            column=2,
            sticky="ew",
            padx=(6, 0),
            pady=(4, 0),
        )

        ttk.Label(input_panel, text="Raster value mode").grid(row=8, column=0, sticky="w", pady=(8, 0))
        ttk.Combobox(
            input_panel,
            textvariable=self.value_mode_var,
            values=["count", "density"],
            state="readonly",
        ).grid(row=8, column=1, columnspan=2, sticky="ew", padx=(8, 0), pady=(8, 0))

        self.validate_button = ttk.Button(input_panel, text="Validate Inputs", command=self.validate_inputs)
        self.validate_button.grid(row=9, column=0, columnspan=3, sticky="ew", pady=(10, 0))

        input_panel.columnconfigure(1, weight=1)
        input_panel.columnconfigure(2, weight=1)

        controls_panel = ttk.LabelFrame(left_panel, text="Simulation Control Buttons", padding=10)
        controls_panel.pack(fill=tk.X, pady=(0, 10))

        self.start_button = ttk.Button(controls_panel, text="Start / Run", command=self.start_run)
        self.pause_button = ttk.Button(controls_panel, text="Pause", command=self.pause_animation)
        self.resume_button = ttk.Button(controls_panel, text="Resume", command=self.resume_animation)
        self.step_button = ttk.Button(controls_panel, text="Step Forward", command=self.step_forward)
        self.reset_button = ttk.Button(controls_panel, text="Reset", command=self.reset_simulation)
        self.export_button = ttk.Button(controls_panel, text="Export Results", command=self.export_results)

        self.start_button.grid(row=0, column=0, sticky="ew", padx=(0, 4), pady=(0, 4))
        self.pause_button.grid(row=0, column=1, sticky="ew", padx=(4, 0), pady=(0, 4))
        self.resume_button.grid(row=1, column=0, sticky="ew", padx=(0, 4), pady=(4, 0))
        self.step_button.grid(row=1, column=1, sticky="ew", padx=(4, 0), pady=(4, 0))
        self.reset_button.grid(row=2, column=0, sticky="ew", padx=(0, 4), pady=(8, 0))
        self.export_button.grid(row=2, column=1, sticky="ew", padx=(4, 0), pady=(8, 0))
        controls_panel.columnconfigure(0, weight=1)
        controls_panel.columnconfigure(1, weight=1)

        output_panel = ttk.LabelFrame(left_panel, text="Output Display Panel", padding=10)
        output_panel.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        ttk.Label(output_panel, text="Total affected population:").grid(row=0, column=0, sticky="w")
        ttk.Label(output_panel, textvariable=self.total_population_var).grid(row=0, column=1, sticky="e")

        ttk.Label(output_panel, text="Estimated casualties:").grid(row=1, column=0, sticky="w", pady=(4, 0))
        ttk.Label(output_panel, textvariable=self.total_casualties_var).grid(row=1, column=1, sticky="e", pady=(4, 0))

        ttk.Label(output_panel, text="Current frame:").grid(row=2, column=0, sticky="w", pady=(4, 0))
        ttk.Label(output_panel, textvariable=self.frame_label_var).grid(row=2, column=1, sticky="e", pady=(4, 0))

        ttk.Label(output_panel, text="Progress:").grid(row=3, column=0, sticky="w", pady=(4, 6))
        ttk.Label(output_panel, textvariable=self.progress_label_var).grid(row=3, column=1, sticky="e", pady=(4, 6))

        table_columns = ("zone", "radius", "population", "casualties")
        self.zone_table = ttk.Treeview(output_panel, columns=table_columns, show="headings", height=7)
        self.zone_table.heading("zone", text="Damage zone")
        self.zone_table.heading("radius", text="Radius (km)")
        self.zone_table.heading("population", text="Population")
        self.zone_table.heading("casualties", text="Casualties")
        self.zone_table.column("zone", width=135, anchor="w")
        self.zone_table.column("radius", width=85, anchor="e")
        self.zone_table.column("population", width=95, anchor="e")
        self.zone_table.column("casualties", width=95, anchor="e")
        self.zone_table.grid(row=4, column=0, columnspan=2, sticky="nsew")

        table_scroll = ttk.Scrollbar(output_panel, orient="vertical", command=self.zone_table.yview)
        self.zone_table.configure(yscroll=table_scroll.set)
        table_scroll.grid(row=4, column=2, sticky="ns")

        output_panel.columnconfigure(0, weight=1)
        output_panel.columnconfigure(1, weight=1)
        output_panel.rowconfigure(4, weight=1)

        toggles_panel = ttk.LabelFrame(left_panel, text="Blast Zone Visibility (Bonus)", padding=10)
        toggles_panel.pack(fill=tk.X)
        for row_index, zone_name in enumerate(ZONE_ORDER):
            ttk.Checkbutton(
                toggles_panel,
                text=ZONE_LABELS[zone_name],
                variable=self.zone_visibility_vars[zone_name],
                command=self._on_zone_visibility_change,
            ).grid(row=row_index, column=0, sticky="w")

        visualization_panel = ttk.LabelFrame(right_panel, text="Visualization Panel", padding=8)
        visualization_panel.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        temporal_panel = ttk.LabelFrame(right_panel, text="Temporal Evolution / Animation Panel", padding=8)
        temporal_panel.pack(fill=tk.BOTH, expand=True)

        self.map_figure = Figure(figsize=(8, 5.5), dpi=100)
        self.map_axis = self.map_figure.add_subplot(111)
        self.map_canvas = FigureCanvasTkAgg(self.map_figure, master=visualization_panel)
        self.map_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        self.timeline_figure = Figure(figsize=(8, 3), dpi=100)
        self.timeline_axis = self.timeline_figure.add_subplot(111)
        self.timeline_canvas = FigureCanvasTkAgg(self.timeline_figure, master=temporal_panel)
        self.timeline_canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        status_label = ttk.Label(self, textvariable=self.status_var, anchor="w")
        status_label.pack(fill=tk.X, padx=12, pady=(0, 8))

    def _setup_initial_plots(self) -> None:
        self.map_axis.clear()
        self.map_axis.set_title("Population Density and Blast Zones")
        self.map_axis.text(
            0.5,
            0.5,
            "Press Start / Run to compute and animate results.",
            ha="center",
            va="center",
            transform=self.map_axis.transAxes,
        )
        self.map_axis.set_axis_off()
        self.map_figure.tight_layout()
        self.map_canvas.draw_idle()

        self.timeline_axis.clear()
        self.timeline_axis.set_title("Radius Expansion Over Time")
        self.timeline_axis.text(
            0.5,
            0.5,
            "The temporal evolution chart appears after a simulation run.",
            ha="center",
            va="center",
            transform=self.timeline_axis.transAxes,
        )
        self.timeline_axis.set_axis_off()
        self.timeline_figure.tight_layout()
        self.timeline_canvas.draw_idle()

    def _yield_range_for_unit(self, unit: str) -> tuple[float, float]:
        if unit == "mt":
            return 0.001, 50.0
        return 0.1, 50000.0

    def _on_yield_unit_change(self, *_: object) -> None:
        unit = self.yield_unit_var.get().strip().lower() or "kt"
        minimum, maximum = self._yield_range_for_unit(unit)
        self.yield_scale.configure(from_=minimum, to=maximum)

        try:
            current_value = float(self.yield_value_var.get())
        except ValueError:
            current_value = minimum

        clamped = min(max(current_value, minimum), maximum)
        self.yield_scale_var.set(clamped)
        self.yield_value_var.set(self._format_decimal(clamped))

    def _on_yield_scale_change(self, raw_value: str) -> None:
        try:
            numeric_value = float(raw_value)
        except ValueError:
            return
        self.yield_value_var.set(self._format_decimal(numeric_value))

    def _sync_yield_from_entry(self, _: object | None = None) -> None:
        unit = self.yield_unit_var.get().strip().lower() or "kt"
        minimum, maximum = self._yield_range_for_unit(unit)
        try:
            numeric_value = float(self.yield_value_var.get())
        except ValueError:
            numeric_value = minimum
        clamped = min(max(numeric_value, minimum), maximum)
        self.yield_scale_var.set(clamped)
        self.yield_value_var.set(self._format_decimal(clamped))

    def _on_altitude_toggle(self, *_: object) -> None:
        enabled = self.altitude_enabled_var.get()
        entry_state = "normal" if enabled else "disabled"
        scale_state = "normal" if enabled else "disabled"
        self.altitude_entry.configure(state=entry_state)
        self.altitude_scale.configure(state=scale_state)

        if not enabled:
            self.altitude_var.set("0.0")
            self.altitude_scale_var.set(0.0)

    def _on_altitude_scale_change(self, raw_value: str) -> None:
        try:
            numeric_value = float(raw_value)
        except ValueError:
            return
        self.altitude_var.set(self._format_decimal(numeric_value))

    def _sync_altitude_from_entry(self, _: object | None = None) -> None:
        try:
            numeric_value = float(self.altitude_var.get())
        except ValueError:
            numeric_value = 0.0
        clamped = min(max(numeric_value, 0.0), 50000.0)
        self.altitude_scale_var.set(clamped)
        self.altitude_var.set(self._format_decimal(clamped))

    def _browse_raster_file(self) -> None:
        selected_file = filedialog.askopenfilename(
            title="Select population raster",
            filetypes=[("GeoTIFF", "*.tif *.tiff"), ("All files", "*.*")],
        )
        if selected_file:
            self.population_raster_var.set(selected_file)

    def _validate_inputs(self, *, show_error: bool) -> ValidatedInputs | None:
        unit = self.yield_unit_var.get().strip().lower()
        if unit not in {"kt", "mt"}:
            return self._validation_error("Yield unit must be kt or mt.", show_error)

        minimum_yield, maximum_yield = self._yield_range_for_unit(unit)

        try:
            yield_value = float(self.yield_value_var.get())
        except ValueError:
            return self._validation_error("Yield must be numeric.", show_error)
        if not (minimum_yield <= yield_value <= maximum_yield):
            return self._validation_error(
                f"Yield must be between {minimum_yield:g} and {maximum_yield:g} {unit}.",
                show_error,
            )

        try:
            latitude = float(self.latitude_var.get())
        except ValueError:
            return self._validation_error("Latitude must be numeric.", show_error)
        if not (-90.0 <= latitude <= 90.0):
            return self._validation_error("Latitude must be in [-90, 90].", show_error)

        try:
            longitude = float(self.longitude_var.get())
        except ValueError:
            return self._validation_error("Longitude must be numeric.", show_error)
        if not (-180.0 <= longitude <= 180.0):
            return self._validation_error("Longitude must be in [-180, 180].", show_error)

        altitude_m = 0.0
        if self.altitude_enabled_var.get():
            try:
                altitude_m = float(self.altitude_var.get())
            except ValueError:
                return self._validation_error("Altitude must be numeric.", show_error)
            if not (0.0 <= altitude_m <= 50000.0):
                return self._validation_error("Altitude must be between 0 and 50000 meters.", show_error)

        raster_path = self.population_raster_var.get().strip()
        if not raster_path:
            return self._validation_error("Population raster path is required.", show_error)

        normalized_raster_path = os.path.abspath(raster_path)
        if not os.path.isfile(normalized_raster_path):
            return self._validation_error("Population raster file was not found.", show_error)

        value_mode = self.value_mode_var.get().strip().lower()
        if value_mode not in {"count", "density"}:
            return self._validation_error("Value mode must be count or density.", show_error)

        self.population_raster_var.set(normalized_raster_path)
        self.yield_value_var.set(self._format_decimal(yield_value))
        self.altitude_var.set(self._format_decimal(altitude_m))

        return ValidatedInputs(
            simulation_input=SimulationInput(
                yield_value=yield_value,
                yield_unit=unit,
                latitude=latitude,
                longitude=longitude,
                altitude_m=altitude_m,
            ),
            population_raster_path=normalized_raster_path,
            value_mode=value_mode,
        )

    def _validation_error(self, message: str, show_error: bool) -> None:
        if show_error:
            messagebox.showerror("Invalid Inputs", message)
        return None

    def validate_inputs(self) -> None:
        validated = self._validate_inputs(show_error=True)
        if validated is not None:
            self.status_var.set("Input validation succeeded.")

    def start_run(self) -> None:
        if self.worker_future is not None and not self.worker_future.done():
            return

        validated = self._validate_inputs(show_error=True)
        if validated is None:
            return

        self.context = None
        self.zone_lines = {}
        self.timeline_lines = {}
        self.timeline_marker = None

        self.current_frame = 0
        self.is_animating = False
        self.frame_label_var.set(f"Frame 0 / {self.total_frames}")
        self.progress_label_var.set("0.0%")
        self.status_var.set("Running simulation in background...")

        self.worker_future = self.executor.submit(
            _build_visualization_context,
            validated.simulation_input,
            validated.population_raster_path,
            validated.value_mode,
        )

        self._refresh_control_states()
        self.after(120, self._poll_worker_future)

    def _poll_worker_future(self) -> None:
        if self.worker_future is None:
            return

        if not self.worker_future.done():
            self.after(120, self._poll_worker_future)
            return

        try:
            self.context = self.worker_future.result()
        except Exception as exc:  # noqa: BLE001
            self.context = None
            self.status_var.set("Simulation failed.")
            messagebox.showerror("Simulation Error", str(exc))
            self._setup_initial_plots()
            self._reset_table_values()
            self.worker_future = None
            self._refresh_control_states()
            return

        self.worker_future = None
        self.current_frame = 0
        self._update_output_panel(self.context.result)
        self._initialize_visual_elements()
        self._render_current_frame()

        self.is_animating = True
        self.status_var.set("Simulation finished. Animation running.")
        self._refresh_control_states()
        self._animation_tick()

    def pause_animation(self) -> None:
        if self.context is None:
            return
        self.is_animating = False
        self.status_var.set("Animation paused.")
        self._refresh_control_states()

    def resume_animation(self) -> None:
        if self.context is None:
            return
        if self.current_frame >= self.total_frames:
            self.status_var.set("Animation already reached the final frame.")
            self._refresh_control_states()
            return

        self.is_animating = True
        self.status_var.set("Animation resumed.")
        self._refresh_control_states()
        self._animation_tick()

    def step_forward(self) -> None:
        if self.context is None:
            messagebox.showinfo("No Simulation", "Run a simulation before stepping forward.")
            return

        self.is_animating = False
        if self.current_frame < self.total_frames:
            self.current_frame += 1
            self._render_current_frame()
            self.status_var.set("Stepped forward by one frame.")
        else:
            self.status_var.set("Already at final frame.")

        self._refresh_control_states()

    def _animation_tick(self) -> None:
        if not self.is_animating or self.context is None:
            return

        if self.current_frame >= self.total_frames:
            self.is_animating = False
            self.status_var.set("Animation reached final frame.")
            self._refresh_control_states()
            return

        self.current_frame += 1
        self._render_current_frame()
        self.after(self.frame_delay_ms, self._animation_tick)

    def _initialize_visual_elements(self) -> None:
        if self.context is None:
            return

        result = self.context.result
        center_lat = float(result.input_parameters["latitude"])
        center_lon = float(result.input_parameters["longitude"])
        left, right, bottom, top = self.context.extent

        self.map_axis.clear()
        self.map_axis.set_axis_on()

        vmax = np.percentile(self.context.display_values, 99.0) if self.context.display_values.size else 1.0
        self.map_axis.imshow(
            self.context.display_values,
            extent=(left, right, bottom, top),
            cmap="YlOrRd",
            origin="upper",
            vmin=0.0,
            vmax=max(vmax, 1.0),
        )
        self.map_axis.scatter(center_lon, center_lat, color="black", s=30, marker="x", label="Detonation")

        self.zone_lines.clear()
        for zone_name in ZONE_ORDER:
            line_artist, = self.map_axis.plot(
                [],
                [],
                color=ZONE_COLORS[zone_name],
                linewidth=2.0,
                label=ZONE_LABELS[zone_name],
            )
            self.zone_lines[zone_name] = line_artist

        self.map_axis.set_title("Population Overlay with Animated Blast Zones")
        self.map_axis.set_xlabel("Longitude")
        self.map_axis.set_ylabel("Latitude")
        self.map_axis.legend(loc="upper right", framealpha=0.95)
        self.map_figure.tight_layout()

        self.timeline_axis.clear()
        self.timeline_axis.set_axis_on()

        max_radius = max(result.effect_radii_km.values())
        self.timeline_axis.set_xlim(0, self.total_frames)
        self.timeline_axis.set_ylim(0, max(max_radius * 1.1, 1.0))
        self.timeline_axis.set_title("Temporal Evolution of Effect Radii")
        self.timeline_axis.set_xlabel("Frame")
        self.timeline_axis.set_ylabel("Radius (km)")
        self.timeline_axis.grid(alpha=0.3)

        self.timeline_lines.clear()
        for zone_name in ZONE_ORDER:
            line_artist, = self.timeline_axis.plot(
                [],
                [],
                color=ZONE_COLORS[zone_name],
                linewidth=2.0,
                label=ZONE_LABELS[zone_name],
            )
            self.timeline_lines[zone_name] = line_artist

        self.timeline_marker = self.timeline_axis.axvline(
            0,
            color="#111111",
            linestyle="--",
            linewidth=1.2,
            label="Current frame",
        )
        self.timeline_axis.legend(loc="upper left")
        self.timeline_figure.tight_layout()

        self.map_canvas.draw_idle()
        self.timeline_canvas.draw_idle()

    def _render_current_frame(self) -> None:
        if self.context is None:
            return

        result = self.context.result
        center_lat = float(result.input_parameters["latitude"])
        center_lon = float(result.input_parameters["longitude"])

        progress = self.current_frame / float(self.total_frames)

        for zone_name in ZONE_ORDER:
            final_radius = result.effect_radii_km[zone_name]
            current_radius = final_radius * progress
            is_visible = self.zone_visibility_vars[zone_name].get()

            map_line = self.zone_lines.get(zone_name)
            if map_line is not None:
                if is_visible and current_radius > 0.0:
                    lon_points, lat_points = circle_lonlat(center_lat, center_lon, current_radius)
                    map_line.set_data(lon_points, lat_points)
                    map_line.set_visible(True)
                else:
                    map_line.set_data([], [])
                    map_line.set_visible(False)

            timeline_line = self.timeline_lines.get(zone_name)
            if timeline_line is not None:
                if is_visible:
                    x_values = np.arange(self.current_frame + 1, dtype=float)
                    y_values = (x_values / float(self.total_frames)) * final_radius
                    timeline_line.set_data(x_values, y_values)
                    timeline_line.set_visible(True)
                else:
                    timeline_line.set_data([], [])
                    timeline_line.set_visible(False)

        if self.timeline_marker is not None:
            self.timeline_marker.set_xdata([self.current_frame, self.current_frame])

        self.frame_label_var.set(f"Frame {self.current_frame} / {self.total_frames}")
        self.progress_label_var.set(f"{progress * 100.0:.1f}%")

        self.map_canvas.draw_idle()
        self.timeline_canvas.draw_idle()

    def _on_zone_visibility_change(self) -> None:
        if self.context is not None:
            self._render_current_frame()

    def reset_simulation(self) -> None:
        if self.worker_future is not None and not self.worker_future.done():
            messagebox.showinfo(
                "Simulation Running",
                "Please wait for the current simulation to finish before resetting.",
            )
            return

        self.is_animating = False
        self.context = None
        self.current_frame = 0
        self.frame_label_var.set(f"Frame 0 / {self.total_frames}")
        self.progress_label_var.set("0.0%")
        self.status_var.set("Simulation reset.")

        self._reset_table_values()
        self._setup_initial_plots()
        self._refresh_control_states()

    def export_results(self) -> None:
        if self.context is None:
            messagebox.showinfo("No Results", "Run a simulation before exporting results.")
            return

        default_name = "simulation_result.json"
        export_path = filedialog.asksaveasfilename(
            title="Export simulation result",
            initialdir=str(Path.cwd() / "outputs"),
            initialfile=default_name,
            defaultextension=".json",
            filetypes=[("JSON", "*.json"), ("CSV", "*.csv")],
        )

        if not export_path:
            return

        export_extension = Path(export_path).suffix.lower()
        result = self.context.result

        try:
            if export_extension == ".csv":
                self._export_csv(result, export_path)
            else:
                save_result_json(result, export_path)
        except OSError as exc:
            messagebox.showerror("Export Error", str(exc))
            return

        self.status_var.set(f"Results exported to: {export_path}")

    def _export_csv(self, result: SimulationResult, output_path: str) -> None:
        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        with open(output_path, "w", encoding="utf-8", newline="") as file_handle:
            writer = csv.writer(file_handle)
            writer.writerow(["metric", "value"])
            writer.writerow(["yield_value", result.input_parameters["yield_value"]])
            writer.writerow(["yield_unit", result.input_parameters["yield_unit"]])
            writer.writerow(["latitude", result.input_parameters["latitude"]])
            writer.writerow(["longitude", result.input_parameters["longitude"]])
            writer.writerow(["altitude_m", result.input_parameters["altitude_m"]])
            writer.writerow(["value_mode", result.input_parameters["value_mode"]])
            writer.writerow(["total_affected_population", result.total_affected_population])
            writer.writerow(["total_estimated_casualties", result.total_estimated_casualties])

            writer.writerow([])
            writer.writerow(["zone", "radius_km", "population_by_effect", "population_by_ring", "casualties_by_ring"])
            for zone_name in ZONE_ORDER:
                ring_name = ZONE_TO_RING[zone_name]
                writer.writerow(
                    [
                        zone_name,
                        result.effect_radii_km.get(zone_name, 0.0),
                        result.population_by_effect.get(zone_name, 0.0),
                        result.population_by_ring.get(ring_name, 0.0),
                        result.casualties_by_ring.get(ring_name, 0.0),
                    ]
                )

    def _update_output_panel(self, result: SimulationResult) -> None:
        self.total_population_var.set(f"{result.total_affected_population:,.0f}")
        self.total_casualties_var.set(f"{result.total_estimated_casualties:,.0f}")

        self.zone_table.delete(*self.zone_table.get_children())
        for zone_name in ZONE_ORDER:
            ring_name = ZONE_TO_RING[zone_name]
            self.zone_table.insert(
                "",
                tk.END,
                values=(
                    ZONE_LABELS[zone_name],
                    f"{result.effect_radii_km.get(zone_name, 0.0):.2f}",
                    f"{result.population_by_effect.get(zone_name, 0.0):,.0f}",
                    f"{result.casualties_by_ring.get(ring_name, 0.0):,.0f}",
                ),
            )

    def _reset_table_values(self) -> None:
        self.total_population_var.set("0")
        self.total_casualties_var.set("0")

        self.zone_table.delete(*self.zone_table.get_children())
        for zone_name in ZONE_ORDER:
            self.zone_table.insert(
                "",
                tk.END,
                values=(ZONE_LABELS[zone_name], "0.00", "0", "0"),
            )

    def _refresh_control_states(self) -> None:
        is_loading = self.worker_future is not None and not self.worker_future.done()
        has_context = self.context is not None
        at_final_frame = self.current_frame >= self.total_frames

        self.start_button.configure(state="disabled" if is_loading else "normal")
        self.validate_button.configure(state="disabled" if is_loading else "normal")

        self.pause_button.configure(state="normal" if has_context and self.is_animating else "disabled")

        can_advance_manually = has_context and not self.is_animating and not at_final_frame
        self.resume_button.configure(state="normal" if can_advance_manually else "disabled")
        self.step_button.configure(state="normal" if can_advance_manually else "disabled")

        self.reset_button.configure(state="normal" if has_context and not is_loading else "disabled")
        self.export_button.configure(state="normal" if has_context else "disabled")

    def _on_close(self) -> None:
        self.is_animating = False
        self.executor.shutdown(wait=False, cancel_futures=True)
        self.destroy()

    @staticmethod
    def _format_decimal(value: float) -> str:
        return f"{value:.3f}".rstrip("0").rstrip(".")


def launch_gui() -> None:
    app = SimulationGui()
    app.mainloop()
