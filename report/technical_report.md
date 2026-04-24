# Simulation and Estimation of Human and Environmental Impacts of a Nuclear Explosion Based on Key Parameters (Yield, Detonation Altitude, and Population Density)

## Project Credits
Achouri Mohamed Tahar  
Derarja Mohamed  
Djaballah Abdelfatah

## Abstract
This project presents a university-level computational framework for estimating human exposure and potential casualties from a simplified nuclear detonation scenario. The simulation uses three main inputs: explosive yield, detonation altitude, and local population distribution. The model computes effect radii for fireball, blast overpressure zones, and thermal radiation using scaled power-law relationships. Geospatial population data from raster products (GeoTIFF) are integrated to estimate affected populations through circular overlays centered on a user-defined location.

The implementation is designed for reproducibility and educational use, combining mathematical modeling with practical geospatial processing in Python. The workflow uses numpy for numerical computations, rasterio for population raster handling, and matplotlib for map-based visualization of impact zones. A ring-based casualty model is then applied to produce zone-level and total casualty estimates. The report emphasizes methodological transparency, assumptions, and limitations, including the intentional exclusion of fallout transport, meteorological effects, terrain shielding, and building protection heterogeneity.

Results are presented as hypothetical outputs to demonstrate how different yields and altitudes influence estimated impact extent and exposure. The framework supports risk analysis and preparedness exercises in academic contexts while remaining computationally manageable and ethically constrained to humanitarian and civil defense modeling.

## 1. Introduction
### 1.1 Context: Risk Analysis and Disaster Modeling
Quantitative disaster-risk modeling supports planning in emergency management, urban resilience, and public safety policy. In high-consequence scenarios, simulation models help decision-makers evaluate potential impacts, compare assumptions, and prioritize response strategies. Nuclear detonation impact modeling is a severe but academically relevant case for understanding multi-hazard interactions between physical effects and population exposure.

### 1.2 Motivation
The motivation of this project is to build a realistic but tractable computational system suitable for university coursework. The objective is not to reproduce classified or highly detailed weapons-effect software, but to create a transparent educational model that demonstrates:
- effect-radius scaling,
- geospatial population integration,
- basic casualty estimation,
- interpretable visual outputs for risk communication.

## 2. Problem Statement
Given a detonation location and core physical parameters, estimate:
1. radii of major damage effects,
2. total population potentially affected,
3. breakdown of exposure by damage zone,
4. simplified casualty estimates based on zone-specific damage factors.

The challenge is to couple mathematical scaling laws with spatial population data while preserving simplicity and reproducibility.

## 3. Objectives
1. Develop simplified equations linking explosive yield to blast, fireball, and thermal radii.
2. Include optional detonation altitude as an attenuation factor in blast coupling.
3. Integrate gridded population datasets (GeoTIFF) into an exposure calculation pipeline.
4. Produce zone-wise affected population and estimated casualties.
5. Visualize results as static and optional interactive maps.
6. Provide a clean, implementable Python project structure for academic submission.

## 4. Methodology
The proposed methodology follows five stages:

1. Input acquisition:
- Yield value and unit (kt or mt),
- Detonation coordinates (latitude, longitude),
- Optional altitude,
- Population raster path.

2. Physical effect calculation:
- Apply scaling equations to estimate effect radii.

3. Spatial overlay:
- Read GeoTIFF values near the detonation center,
- Compute cell-wise distance using the Haversine formula,
- Select cells within each effect radius.

4. Population aggregation:
- Compute cumulative population inside each radius,
- Convert cumulative values to non-overlapping rings.

5. Casualty estimation and visualization:
- Apply damage factors by ring,
- Save structured outputs and maps.

## 5. Mathematical Modeling
### 5.1 Variables and Notation
- \(Y\): explosive yield (in kilotons, kt)
- \(R\): effect radius (km)
- \(k\): empirical coefficient
- \(h\): detonation altitude (m)
- \(P_i\): population in damage ring \(i\)
- \(d_i\): damage factor for ring \(i\)
- \(C_i\): estimated casualties in ring \(i\)

### 5.2 Blast Radius Scaling
For blast overpressure zones, the model uses cube-root scaling:

$$
R_{blast} = k_{blast} \cdot Y^{1/3}
$$

For multiple overpressure thresholds:

$$
R_{1psi} = k_{1psi} \cdot Y^{1/3}, \quad
R_{5psi} = k_{5psi} \cdot Y^{1/3}, \quad
R_{20psi} = k_{20psi} \cdot Y^{1/3}
$$

Used coefficients (demonstration values):
- \(k_{1psi}=1.20\)
- \(k_{5psi}=0.72\)
- \(k_{20psi}=0.42\)

### 5.3 Fireball Radius
The fireball radius is modeled as:

$$
R_{fireball} = k_f \cdot Y^{0.4}
$$

with \(k_f = 0.16\).

### 5.4 Thermal Radiation Radius
Thermal radius is approximated as:

$$
R_{thermal} = k_t \cdot Y^{0.41}
$$

with \(k_t = 1.35\).

### 5.5 Optional Altitude Effect (Simplified)
Blast coupling is reduced with altitude using a monotonic attenuation factor:

$$
A(h) = e^{-h/h_0}
$$

$$
R_{blast,adj} = A(h) \cdot R_{blast}
$$

where \(h_0\) is a calibration constant (here \(h_0=1800\,m\)).

### 5.6 Damage Zones and Casualty Model
Define cumulative population inside radius \(R\) as \(N(R)\). For ordered radii \(R_1 < R_2 < \dots < R_n\), the population in ring \(i\) is:

$$
P_i = N(R_i) - N(R_{i-1}), \quad N(R_0)=0
$$

Casualties per ring:

$$
C_i = P_i \cdot d_i
$$

Total casualties:

$$
C_{total} = \sum_{i=1}^{n} C_i
$$

Example damage factors used in the implementation:
- fireball ring: 0.98
- 20 psi ring: 0.65
- 5 psi ring: 0.25
- 1 psi ring: 0.08
- thermal outer ring: 0.03

These factors are scenario assumptions for educational simulation and should be calibrated for applied studies.

### 5.7 Assumptions and Limitations of the Mathematical Model
1. Coefficients are generalized and not location-calibrated.
2. Altitude effect is simplified to one attenuation law.
3. Thermal and blast effects are treated by concentric rings without directional asymmetry.
4. Casualty factors are deterministic averages and do not encode age, shelter quality, medical response, or uncertainty distributions.

## 6. System Architecture
The system follows a modular architecture:

1. Input Layer:
- command-line arguments for scenario definition.

2. Physics Layer:
- effect radius calculations from scaling laws.

3. Geospatial Layer:
- raster reading, coordinate conversion, distance masking.

4. Impact Layer:
- cumulative and ring-based population aggregation,
- casualty estimation.

5. Output Layer:
- JSON report,
- static map (PNG),
- optional interactive map (HTML).

## 7. Data Sources
Recommended population datasets:

1. WorldPop
- Global gridded population products,
- Available as GeoTIFF,
- Appropriate for high-resolution exposure estimates.

2. NASA SEDAC (GPW)
- Public gridded population datasets,
- Useful for regional and global comparative studies.

### 7.1 GeoTIFF Handling Strategy
- Open raster with rasterio,
- Read only a local window around the detonation point to reduce memory use,
- Use raster affine transform to map between grid indices and geographic coordinates.

### 7.2 Latitude/Longitude to Grid Cell Mapping
Given center \((\phi_0, \lambda_0)\):
- use `dataset.index(lon, lat)` to locate raster row and column,
- use `rasterio.transform.xy` to recover each cell-center coordinate for distance checks.

### 7.3 Population Summation Inside Circular Radius
For each cell center \((\phi_j, \lambda_j)\), compute geodesic distance \(d_j\) using Haversine:

$$
\Delta \phi = \phi_j - \phi_0, \quad \Delta \lambda = \lambda_j - \lambda_0
$$

$$
a = \sin^2\left(\frac{\Delta \phi}{2}\right) +
\cos(\phi_0)\cos(\phi_j)\sin^2\left(\frac{\Delta \lambda}{2}\right)
$$

$$
d_j = 2R_{earth}\arctan2\left(\sqrt{a}, \sqrt{1-a}\right)
$$

If \(d_j \le R\), include cell population in the sum.

## 8. Implementation Details
### 8.1 Technology Stack
- numpy: vectorized distance and array operations,
- rasterio: GeoTIFF reading and window extraction,
- matplotlib: static map plots,
- folium (optional): interactive ring maps.

### 8.2 Code Modules
- `src/models.py`: scaling laws, coefficients, altitude factor
- `src/data_handling.py`: Haversine, raster windows, population aggregation
- `src/simulation.py`: full simulation workflow and casualty estimation
- `src/visualization.py`: static and interactive mapping
- `main.py`: command-line orchestration

### 8.3 Simulation Pipeline (Implemented)
1. Read user inputs (yield, location, altitude, raster).
2. Compute radii for fireball, blast zones, and thermal zone.
3. For each radius, aggregate cumulative population from raster cells.
4. Convert cumulative populations into non-overlapping rings.
5. Apply ring-specific damage factors for casualty estimates.
6. Save JSON summary and map outputs.

## 9. Results (Hypothetical Demonstration)
Scenario (hypothetical):
- Yield: 50 kt
- Altitude: 500 m
- Location: dense urban region
- Raster mode: count per cell

Computed radii (approx.):
- fireball: 0.76 km
- blast 20 psi: 1.17 km
- blast 5 psi: 2.01 km
- blast 1 psi: 3.35 km
- thermal: 6.72 km

Hypothetical ring populations and casualties:

| Ring | Population | Damage Factor | Estimated Casualties |
|---|---:|---:|---:|
| Fireball | 10,000 | 0.98 | 9,800 |
| 20 psi | 14,000 | 0.65 | 9,100 |
| 5 psi | 37,000 | 0.25 | 9,250 |
| 1 psi | 70,000 | 0.08 | 5,600 |
| Thermal outer ring | 180,000 | 0.03 | 5,400 |
| **Total** | **311,000 affected** |  | **39,150** |

These values are illustrative outputs showing model behavior under one scenario.

## 10. Discussion
The framework captures expected first-order behavior: larger yields generate larger impact zones, while higher burst altitude reduces modeled blast coupling at ground level. Integration with real population rasters enables context-sensitive estimates that are more informative than uniform-density approximations.

At the same time, casualty outputs must be interpreted as coarse indicators, not predictions. The strongest contribution of this model is comparative scenario analysis (for example, sensitivity to yield and location), not exact fatality forecasting.

## 11. Simplifications and Limitations
This project intentionally applies the following simplifications:

1. Wind and radioactive fallout are ignored.
2. Terrain and urban shielding are ignored.
3. Uniform population distribution is assumed inside each raster cell.
4. Time-of-day mobility and evacuation dynamics are ignored.
5. Medical capacity, shelter quality, and infrastructure resilience are not modeled.
6. Effects are represented as circular zones with isotropic spread.

These constraints keep the project manageable and transparent for university-level simulation work.

## 12. Future Work
1. Add uncertainty quantification (Monte Carlo over coefficients and damage factors).
2. Integrate dynamic population layers (day/night mobility).
3. Add optional fallout and meteorological modules in a separate ethical risk-study extension.
4. Incorporate terrain and land-use modifiers.
5. Validate coefficients with open historical test datasets and peer-reviewed references.

## 13. Conclusion
This project demonstrates a complete, implementable approach for simulation-based estimation of nuclear detonation impacts in an academic risk-analysis context. By combining simplified scaling laws with geospatial population data, the framework provides interpretable estimates of affected populations and casualties across multiple damage zones.

The implementation balances realism and tractability, making it suitable for coursework, methodological demonstration, and comparative scenario analysis. Its modular structure supports future extension toward uncertainty analysis and more advanced physical effects, while maintaining ethical boundaries focused on disaster preparedness and humanitarian modeling.

## References (Suggested)
1. Glasstone, S., and Dolan, P. J. (1977). *The Effects of Nuclear Weapons*.
2. WorldPop Project: https://www.worldpop.org/
3. NASA SEDAC GPW: https://sedac.ciesin.columbia.edu/data/collection/gpw-v4
4. Rasterio Documentation: https://rasterio.readthedocs.io/
