# Simulation and Estimation of Human and Environmental Impacts of a Nuclear Explosion

## Academic Purpose and Scope
This repository contains a university-level simulation project for disaster-risk modeling and emergency planning education. The model is intentionally simplified and is intended for academic analysis only.

The implementation estimates affected population and expected casualties from idealized blast and thermal zones using:
- explosive yield,
- detonation altitude,
- geospatial population raster data.

## Project Credits
- Achouri Mohamed Tahar
- Derarja Mohamed
- Djaballah Abdelfatah

## Safety and Ethics Note
This work is limited to high-level impact estimation for humanitarian preparedness, policy analysis, and simulation coursework. It does not include weapon design, optimization, or operational guidance.

## Repository Structure

```text
M&S/
├─ report/
│  └─ technical_report.md
├─ src/
│  ├─ __init__.py
│  ├─ models.py
│  ├─ data_handling.py
│  ├─ simulation.py
│  └─ visualization.py
├─ outputs/                 # created at runtime
├─ main.py
├─ requirements.txt
└─ README.md
```

## Quick Start
1. Install dependencies:
   - `pip install -r requirements.txt`
2. Run simulation:
   - `python main.py --yield-value 20 --yield-unit kt --latitude 36.75 --longitude 3.04 --altitude-m 300 --population-raster data/population.tif --value-mode count`
3. Check generated artifacts in `outputs/`:
   - `simulation_result.json`
   - `impact_map.png`
   - `impact_map.html` (optional, when `--save-folium` is used)

## Input Data
Use GeoTIFF population products such as WorldPop or NASA SEDAC Gridded Population of the World. The model supports:
- `count`: pixel values are people per cell,
- `density`: pixel values are people per km^2 (converted internally with approximate pixel area).
