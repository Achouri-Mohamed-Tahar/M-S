<div align="center">

# University Batna 2

## Module: Modélisation and Simulation

### Project Report

## Simulation et estimation des impacts humains et environnementaux d’une explosion nucléaire en fonction de différents paramètres

---

### Group Members

- Achouri Mohamed Tahar
- Derardja Mohamed
- Djaballah Abdelfatah

---

Academic year: 2025-2026  
Submission type: Technical scientific report  
Project orientation: Risk analysis and humanitarian preparedness simulation

</div>

\newpage

## 1. Abstract

This report presents a university-level simulation framework for estimating human and environmental impacts of a hypothetical nuclear explosion as a function of yield, burst altitude, and local population distribution. The objective is to support scientific modeling, disaster-risk analysis, and emergency planning education. The system intentionally focuses on impact estimation and comparative scenario analysis; it does not address weapon design, optimization, or operational use.

The implemented workflow combines simplified physical scaling laws with geospatial population data in GeoTIFF format. The physical component computes fireball, blast (20 psi, 5 psi, 1 psi), and thermal effect radii using empirical power-law relations. The geospatial component integrates these circular zones over raster population grids and estimates cumulative and ring-based exposed population. A deterministic casualty model is then applied per ring using explicit damage factors.

The software implementation is modular and reproducible. The command-line interface allows batch scenario execution, while the graphical interface supports interactive simulation, visual animation of zone expansion, and export of results. Numerical experiments performed on the project dataset show strong sensitivity to yield and strong dependence on local population density. In dense urban settings, the model predicts orders-of-magnitude larger affected population than in low-density zones for similar physical parameters.

The report documents methodology, assumptions, architecture, implementation, and scenario results. It also discusses uncertainty sources and model limitations, including omission of fallout transport, meteorological effects, structural shielding heterogeneity, and dynamic human behavior. The project demonstrates how physically motivated approximations and geospatial analytics can be integrated into a coherent academic simulation system for risk-aware decision support.

## 2. Introduction

### 2.1 Context: Risk analysis and disaster modeling

High-consequence disaster modeling is a central component of modern risk governance. Public institutions, civil protection agencies, and urban planners use simulation to evaluate exposure, compare intervention strategies, and improve preparedness. In this context, nuclear-detonation scenarios represent extreme events where rapid estimation of impacted population, spatial extent, and potential severity is essential for emergency framing.

From a scientific perspective, this type of problem combines several domains:

- hazard modeling (blast and thermal effects),
- geospatial analytics (raster data, coordinate transformations, masking),
- uncertainty-aware interpretation,
- decision-support communication through maps and structured metrics.

A complete real-world model is extremely complex and often requires classified details, advanced atmospheric transport models, structural vulnerability databases, and dynamic behavioral simulation. A university project, however, can still produce valuable insights by adopting transparent assumptions and validating internal consistency.

### 2.2 Motivation

The motivation of this work is threefold.

First, there is a pedagogical motivation. The project is an applied exercise in mathematical modeling and simulation engineering: translating equations into software, integrating heterogeneous data, and producing interpretable outputs.

Second, there is a methodological motivation. Many students learn equations and coding separately. This project bridges both by implementing a complete pipeline from parameter input to final geospatial outputs and quantitative indicators.

Third, there is a societal motivation. While the scenario is severe, the purpose is humanitarian and preventive. By quantifying potential exposure under explicit assumptions, the framework can support academic discussions about resilience, land-use planning, and emergency prioritization.

## 3. Problem Statement

The core problem addressed in this project is:

Given a hypothetical detonation point and a set of physical parameters (yield, burst altitude), how can we estimate in a reproducible and transparent way:

- the spatial extent of major impact zones,
- the population potentially exposed in each zone,
- an aggregated indicator of expected casualties,
- and interpretable visualization products usable in technical reporting?

This problem is constrained by practical and ethical boundaries.

- The model must remain computationally lightweight and reproducible on standard academic hardware.
- Input data must rely on open geospatial sources.
- Outputs must remain within the scope of risk analysis, not tactical optimization.

The principal technical challenge is coupling simplified physics with geospatial population integration while preserving numerical consistency and code modularity.

## 4. Objectives

The project objectives are defined as follows.

1. Build a simplified mathematical model linking explosive yield to fireball, blast, and thermal radii.
2. Introduce burst altitude as an attenuation factor affecting blast coupling at ground level.
3. Integrate gridded population data (GeoTIFF) to estimate exposed population spatially.
4. Compute cumulative population by effect radius and derive non-overlapping ring populations.
5. Estimate casualties by applying zone-specific damage coefficients.
6. Provide two user interaction modes:
- command-line mode for reproducible scenario execution,
- graphical mode for interactive simulation and animation.
7. Export structured outputs (JSON/CSV) and visual outputs (map image and optional interactive map).
8. Analyze at least three scenarios with different yields and different population densities (urban versus rural context).

## 5. Background and Related Work

### 5.1 Classical effects modeling

Open literature on explosion effects commonly uses scaled-distance or power-law approximations. A widely used approach is cube-root scaling for blast overpressure effects, where radius is proportional to $Y^{1/3}$ with $Y$ in kilotons. Thermal and fireball scaling are usually represented by related power functions with exponents close to, but not always equal to, $1/3$.

These models are not intended to capture every physical mechanism. Instead, they provide first-order estimates suitable for sensitivity analysis and comparative studies. Their principal value lies in relative trends: larger yield implies larger impacted area, and therefore potentially larger exposure where population exists.

### 5.2 Geospatial exposure modeling

Population-exposure estimation is commonly performed by overlaying hazard footprints with gridded population data. Raster datasets store population values by cell, enabling direct numerical integration over spatial masks. For circular hazard zones, each raster cell is included if its center lies inside the radius.

The project follows this approach. Distances between the detonation center and cell centers are computed by a vectorized Haversine formula, then population values are aggregated inside each radius. The methodology is deterministic and reproducible.

### 5.3 Relation to academic risk-analysis frameworks

The implemented framework aligns with standard disaster-risk decomposition:

- hazard: modeled through effect radii,
- exposure: measured via population inside modeled zones,
- impact proxy: approximated by damage factors.

The framework does not include full vulnerability curves by building type, emergency response capacity, temporal mobility, or atmospheric radionuclide transport. Consequently, results are interpreted as comparative indicators rather than predictive casualty forecasts.

### 5.4 Position of this project relative to existing tools

Advanced professional systems may incorporate:

- high-fidelity atmospheric and fallout dispersion,
- structural damage models,
- probabilistic uncertainty propagation,
- dynamic evacuation simulation.

This project deliberately targets a lower-complexity but transparent tier suitable for university-level scientific work. Its contribution is not maximal realism; it is coherent integration of physics-inspired equations, geospatial data processing, software architecture, and scenario interpretation.

### 5.5 Comparative methodological positioning

To better situate the present work in the scientific landscape, it is useful to compare three broad categories of models.

Category A: high-fidelity operational models.
These systems integrate multiple coupled phenomena and often include restricted technical knowledge, calibrated vulnerability models, and operational workflows linked to national preparedness plans. Their strength is detail and decision-grade precision in specific contexts. Their limitation in academic settings is accessibility, reproducibility, and transparency.

Category B: research-grade open models.
These are often published in peer-reviewed contexts, with partial code and documented assumptions. They can include probabilistic uncertainty, scenario trees, and validated empirical datasets. Their strength is methodological rigor and publication traceability. Their limitation is that they may still require extensive data engineering and computational infrastructure beyond typical undergraduate project constraints.

Category C: educational modular models, which includes this project.
These emphasize interpretability, clear assumptions, and software clarity. Their strength is pedagogical utility, reproducibility in constrained environments, and ease of extension by students. Their limitation is reduced physical realism and deterministic simplifications.

From this perspective, the project is positioned deliberately in Category C, while adopting selected best practices from Category B:

- explicit parameterization,
- structured outputs,
- reproducible scenario execution,
- separated modules for model/data/visualization,
- clear statement of assumptions and excluded effects.

This hybrid approach supports a scientifically responsible educational workflow: enough realism to generate meaningful comparative insights, yet enough simplicity to keep equations and code auditable by students and evaluators.

## 6. Mathematical Modeling

### 6.1 Input variables and notation

Let:

- $Y$ be explosive yield,
- $Y_{kt}$ be yield converted to kilotons,
- $h$ be burst altitude in meters,
- $R_z$ be radius of zone $z$ in km,
- $N(R)$ be cumulative population inside radius $R$,
- $P_i$ be population in ring $i$,
- $d_i$ be damage factor for ring $i$,
- $C_i$ be estimated casualties in ring $i$.

Yield unit conversion is:

$$
Y_{kt}=\begin{cases}
Y, & \text{if unit = kt}\\
1000Y, & \text{if unit = mt}
\end{cases}
$$

### 6.2 Blast radius formulas

The project uses cube-root scaling for blast zones:

$$
R_{blast,z} = k_z \cdot Y_{kt}^{1/3}
$$

with coefficients:

- $k_{1psi}=1.20$,
- $k_{5psi}=0.72$,
- $k_{20psi}=0.42$.

These coefficients are fixed model parameters in the current implementation and represent simplified empirical behavior for educational use.

### 6.3 Fireball and thermal radiation

Fireball radius:

$$
R_{fireball}=k_f \cdot Y_{kt}^{0.40}, \quad k_f=0.16
$$

Thermal radius:

$$
R_{thermal}=k_t \cdot Y_{kt}^{0.41}, \quad k_t=1.35
$$

Using different exponents for fireball and thermal effects helps capture distinct scaling behavior in a simplified form.

### 6.4 Altitude attenuation model

Ground-level blast coupling is reduced with altitude using:

$$
A(h)=\exp\left(-\frac{h}{h_0}\right), \quad h_0=1800\,\text{m}
$$

Adjusted blast radii become:

$$
R_{blast,z}^{adj}=A(h)\cdot R_{blast,z}
$$

In this model, the attenuation is applied to blast zones, while fireball and thermal equations remain unchanged by altitude.

### 6.5 Population integration over raster cells

For each radius $R$, the model computes cumulative population by selecting raster cells satisfying distance condition $d_j \le R$, where $d_j$ is geodesic distance from detonation center to cell center.

Haversine formulation:

$$
\Delta\phi = \phi_j - \phi_0, \quad \Delta\lambda = \lambda_j - \lambda_0
$$

$$
a = \sin^2\left(\frac{\Delta\phi}{2}\right) + \cos(\phi_0)\cos(\phi_j)\sin^2\left(\frac{\Delta\lambda}{2}\right)
$$

$$
d_j = 2R_{earth}\,\arctan2(\sqrt{a},\sqrt{1-a})
$$

with $R_{earth}=6371.0088$ km.

In count mode, pixel values are interpreted as people per cell. In density mode, pixel values (people/km²) are converted using an approximate pixel area derived from latitude and raster transform.

### 6.6 Ring decomposition and casualty estimation

For ordered radii $R_1 < R_2 < \dots < R_n$:

$$
P_i = N(R_i)-N(R_{i-1}), \quad N(R_0)=0
$$

Casualties by ring:

$$
C_i = d_i \cdot P_i
$$

Total estimated casualties:

$$
C_{total}=\sum_i C_i
$$

Damage factors used in the project:

- fireball ring: $d=0.98$
- blast 20 psi ring: $d=0.65$
- blast 5 psi ring: $d=0.25$
- blast 1 psi ring: $d=0.08$
- thermal ring: $d=0.03$

These factors represent deterministic proxies for comparative analysis, not calibrated medical lethality distributions.

### 6.7 Assumptions and limitations of the model

Main assumptions:

- isotropic circular zones,
- static population during event,
- homogeneous vulnerability inside each ring,
- deterministic coefficients.

Main exclusions:

- radioactive fallout transport,
- weather and wind dependency,
- terrain shielding and urban canyon effects,
- building class heterogeneity,
- emergency response and healthcare capacity.

### 6.8 Environmental impact dimensions considered at high level

Although the current implementation focuses on human exposure and casualty proxies, environmental impact is conceptually represented through effect zones that can overlap sensitive land components. In an academic risk framework, environmental impact can be interpreted as the potential disturbance footprint over:

- vegetation and agricultural surfaces,
- freshwater resources,
- urban and peri-urban ecosystems,
- air-quality and thermal stress zones.

In the present model, these effects are not quantified by dedicated biophysical state variables. However, the thermal and blast radii provide a first-order surrogate of area where environmental stress is expected to be significant. This means the model can be extended naturally by replacing or augmenting population rasters with thematic rasters such as:

- land cover classes,
- protected-area masks,
- crop-value layers,
- water-body vulnerability layers.

Mathematically, the same circular masking methodology applies. Instead of summing population values, the algorithm can sum weighted environmental assets or exposed area by class. For example, if $E_j$ is an environmental-value raster cell, one could compute:

$$
E(R)=\sum_{j: d_j\le R} E_j
$$

and then define ring-based environmental stress indicators similarly to casualty rings. This extensibility is an important design advantage: the existing architecture already supports multi-layer risk analysis with limited code refactoring.

The report therefore interprets environmental impact in a principled but high-level way: as a spatial exposure potential derived from physically motivated hazard footprints, pending future inclusion of domain-specific environmental response models.

## 7. Data Sources

### 7.1 Population datasets

The methodology is designed for standard gridded population datasets such as:

- WorldPop,
- NASA SEDAC GPW.

These products provide broad geographic coverage and are suitable for exposure studies where demographic distribution is required at grid-cell level.

### 7.2 Data format: GeoTIFF

GeoTIFF is used because it embeds both raster values and georeferencing metadata. This enables:

- direct conversion between geographic coordinates and raster indices,
- bounded-window extraction for computational efficiency,
- compatibility with Python geospatial libraries.

### 7.3 Dataset handling in this project

The implementation reads only a local window around the detonation point based on the maximal hazard radius. This reduces memory usage and speeds up repeated simulations.

Observed characteristics of the project sample raster:

- approximate bounds: longitude 1.54 to 4.54, latitude 35.25 to 38.25,
- grid size: 300 x 300 cells,
- non-zero values present with high urban concentration zones.

These properties explain the strong contrast between urban and low-density scenario outcomes.

### 7.4 Data-quality considerations

Potential data-related uncertainty comes from:

- census update lag,
- interpolation methods in gridded products,
- day/night population redistribution not represented in static rasters,
- resolution mismatch for small-radius effects.

## 8. System Design and Architecture

### 8.1 Simulation pipeline

The software architecture follows a clear dataflow pipeline.

1. Input stage:
- user provides yield, unit, latitude, longitude, altitude, raster path, mode.

2. Physics stage:
- compute effect radii from scaling equations and altitude attenuation.

3. Geospatial stage:
- open raster,
- derive local geographic bounding box,
- extract window,
- compute cell distances and cumulative populations.

4. Impact stage:
- convert cumulative populations to ring populations,
- apply damage factors,
- aggregate totals.

5. Output stage:
- save structured result (JSON),
- generate static map,
- optionally generate interactive HTML map,
- optionally export CSV from GUI.

### 8.2 Modular architecture

The project is split into dedicated modules.

- models module:
  equations, coefficients, unit conversion, altitude attenuation.
- data_handling module:
  Haversine distance, geographic window extraction, raster aggregation.
- simulation module:
  end-to-end orchestration, ring decomposition, casualty computation.
- visualization module:
  map rendering and zone plotting.
- gui module:
  interactive control flow, animation, validation, export.
- main entry point:
  command-line arguments and batch execution.

This modularization improves maintainability, testing potential, and readability.

### 8.3 GUI architecture

The graphical interface is organized into functionally separated panels.

- Input control panel:
  parameter entry and validation.
- Simulation control panel:
  start, pause, resume, step, reset, export.
- Output panel:
  totals and zone table.
- Visualization panel:
  population heatmap plus blast/thermal circles.
- Temporal evolution panel:
  frame-based radius growth curves.

A background worker thread runs simulation tasks to keep the interface responsive.

### 8.4 Data flow and synchronization

The GUI uses a validated input object, sends it to a background simulation function, receives a visualization context, then updates figures and metrics incrementally per animation frame. This separation between computation and rendering avoids UI blocking and simplifies future extension.

### 8.5 Architecture rationale and engineering trade-offs

Several explicit software-engineering decisions shaped the final architecture.

Decision 1: deterministic core computation.
The core simulation functions are deterministic for identical inputs. This property is valuable for academic evaluation because it guarantees reproducible grading and direct result comparison between runs.

Decision 2: strict module boundaries.
Equations are separated from raster handling and visualization. This prevents hidden coupling, simplifies debugging, and allows independent testing of each layer. For instance, mathematical coefficient changes can be evaluated without touching GUI code.

Decision 3: local window extraction for raster reads.
Reading the full raster at each run would be inefficient. Windowing around the maximal effect radius minimizes memory footprint and accelerates interactive workflows.

Decision 4: ring-based post-processing.
Using cumulative populations alone can obscure zone attribution. Ring decomposition provides clearer interpretation of where casualties are estimated and which effect layer dominates.

Decision 5: dual interaction mode (CLI plus GUI).
The CLI supports scripted experiments and reproducible evidence. The GUI supports exploratory understanding and classroom demonstration. Combining both addresses different user profiles: analyst, evaluator, and learner.

These trade-offs prioritize transparency, computational economy, and educational usability over maximal realism. The resulting architecture remains sufficiently robust for extension toward uncertainty analysis, multi-layer exposure metrics, and alternate user interfaces.

## 9. Implementation

### 9.1 Tools and technologies

Main technologies used in the implemented prototype:

- Python for orchestration and scientific scripting,
- NumPy for vectorized numeric operations,
- Rasterio for GeoTIFF reading and geospatial transforms,
- Matplotlib for static maps and plotting,
- Folium (optional) for interactive HTML map export,
- Tkinter for the current desktop GUI implementation.

About PyQt: the current codebase uses Tkinter for portability and low setup overhead. However, the architecture is compatible with a migration path toward PyQt for richer widget styling and advanced UI workflows in future work.

### 9.2 Key algorithms

Algorithm A: effect radii calculation

```text
Input: yield_value, unit, altitude_m
1. Convert yield to kilotons.
2. Compute blast attenuation factor A(h).
3. Compute fireball radius and thermal radius using power laws.
4. Compute blast radii (1psi, 5psi, 20psi) and multiply by A(h).
5. Return radii dictionary.
```

Algorithm B: cumulative population integration

```text
Input: raster, center(lat,lon), radius R
1. Build geographic bounding box around center using R.
2. Convert bounds to raster window and clip to dataset.
3. Read raster values in window.
4. Compute cell-center lat/lon arrays.
5. Compute Haversine distance to center for each cell.
6. Select cells where distance <= R.
7. Sum selected population values (or density*area in density mode).
8. Return cumulative population N(R).
```

Algorithm C: ring-based casualties

```text
Input: cumulative populations for ordered radii
1. Sort rings by radius.
2. For each ring i: P_i = N(R_i) - N(R_{i-1}).
3. Compute C_i = d_i * P_i.
4. Sum all C_i to get total casualties.
5. Return per-ring and total values.
```

### 9.3 Practical execution modes

Command-line execution supports reproducible scripted experimentation. Typical usage includes parameterized yield/unit, detonation coordinates, altitude, and raster path. The CLI writes machine-readable outputs suitable for post-processing and report generation.

GUI execution supports exploratory analysis. It is useful for classroom demonstration because users can observe how each zone expands over animation frames and how totals change by scenario.

### 9.4 Export and reproducibility

The project exports:

- simulation_result.json (structured full result),
- impact_map.png (static geospatial figure),
- impact_map.html (optional interactive map),
- CSV export from GUI.

These artifacts support both technical validation and academic documentation.

### 9.5 Verification strategy and quality controls

To ensure software reliability in a scientific project context, the implementation follows practical verification controls.

Input validation controls:

- yield positivity and unit constraints,
- coordinate bounds for latitude and longitude,
- altitude bounds and optional activation,
- raster-path existence checks.

Numerical consistency controls:

- sorted radii for ring construction,
- non-negative ring populations via max-based guard,
- deterministic coefficient dictionaries and explicit overrides.

Operational controls:

- structured JSON export after each run,
- optional CSV export for spreadsheet validation,
- map generation inside controlled output directories,
- error handling for no-overlap raster windows.

From a scientific reporting perspective, these controls reduce the risk of silent failures, parameter misconfiguration, and ambiguous outputs. They also support peer verification:

1. rerun same scenario with identical input,
2. compare JSON values,
3. inspect ring decomposition,
4. verify map/radius consistency.

A future enhancement would introduce automated unit tests for each module and regression baselines for selected reference scenarios. Even without full automated test coverage, the current control set is appropriate for a university project and demonstrates responsible simulation practice.

## 10. Simulation Results

### 10.1 Scenario design

To satisfy comparative analysis requirements, four scenarios were executed on the project dataset. Three are sufficient for the assignment, and a fourth is added for cross-check consistency.

- S1: urban context, 20 kt.
- S2: urban context, 150 kt.
- S3: low-density context, 20 kt.
- S4: low-density context, 150 kt.

Coordinates used:

- urban point: latitude 36.75, longitude 3.04,
- low-density point: latitude 38.15, longitude 1.64.

Common settings:

- altitude: 300 m,
- value mode: count,
- same GeoTIFF raster.

### 10.2 Scenario input table

| Scenario | Context | Yield (kt) | Latitude | Longitude | Altitude (m) |
|---|---|---:|---:|---:|---:|
| S1 | Urban | 20 | 36.75 | 3.04 | 300 |
| S2 | Urban | 150 | 36.75 | 3.04 | 300 |
| S3 | Low-density | 20 | 38.15 | 1.64 | 300 |
| S4 | Low-density | 150 | 38.15 | 1.64 | 300 |

### 10.3 Computed radii

| Scenario | Fireball (km) | Blast 20 psi (km) | Blast 5 psi (km) | Blast 1 psi (km) | Thermal (km) |
|---|---:|---:|---:|---:|---:|
| S1 | 0.530 | 0.965 | 1.654 | 2.757 | 4.611 |
| S2 | 1.187 | 1.889 | 3.238 | 5.397 | 10.532 |
| S3 | 0.530 | 0.965 | 1.654 | 2.757 | 4.611 |
| S4 | 1.187 | 1.889 | 3.238 | 5.397 | 10.532 |

The radii are identical between S1/S3 and S2/S4 because physical parameters are the same; only location (population field) differs.

### 10.4 Population and casualty totals

| Scenario | Total affected population | Total estimated casualties | Casualty ratio (%) |
|---|---:|---:|---:|
| S1 (Urban, 20 kt) | 69,426.12 | 6,788.20 | 9.78 |
| S2 (Urban, 150 kt) | 409,810.87 | 30,062.27 | 7.34 |
| S3 (Low-density, 20 kt) | 630.84 | 60.92 | 9.66 |
| S4 (Low-density, 150 kt) | 4,339.31 | 309.11 | 7.12 |

### 10.5 Ring-level details for selected scenarios

#### S1: Urban, 20 kt

| Ring | Population in ring | Damage factor | Estimated casualties |
|---|---:|---:|---:|
| Fireball ring | 0.00 | 0.98 | 0.00 |
| Blast 20 psi ring | 4,740.65 | 0.65 | 3,081.42 |
| Blast 5 psi ring | 4,744.33 | 0.25 | 1,186.08 |
| Blast 1 psi ring | 14,449.27 | 0.08 | 1,155.94 |
| Thermal ring | 45,491.88 | 0.03 | 1,364.76 |

#### S2: Urban, 150 kt

| Ring | Population in ring | Damage factor | Estimated casualties |
|---|---:|---:|---:|
| Fireball ring | 4,740.65 | 0.98 | 4,645.83 |
| Blast 20 psi ring | 4,758.52 | 0.65 | 3,093.04 |
| Blast 5 psi ring | 31,115.35 | 0.25 | 7,778.84 |
| Blast 1 psi ring | 69,373.37 | 0.08 | 5,549.87 |
| Thermal ring | 299,822.97 | 0.03 | 8,994.69 |

#### S3: Low-density, 20 kt

| Ring | Population in ring | Damage factor | Estimated casualties |
|---|---:|---:|---:|
| Fireball ring | 0.00 | 0.98 | 0.00 |
| Blast 20 psi ring | 22.21 | 0.65 | 14.43 |
| Blast 5 psi ring | 101.11 | 0.25 | 25.28 |
| Blast 1 psi ring | 119.70 | 0.08 | 9.58 |
| Thermal ring | 387.83 | 0.03 | 11.63 |

### 10.6 Comparative interpretation

Key observed differences:

- Yield effect in urban context:
  from S1 to S2, affected population increases by about 5.9x and casualties by about 4.4x.
- Density effect at same yield:
  S1 versus S3 (both 20 kt) gives roughly 110x difference in affected population.
- Combined effect:
  S2 versus S3 demonstrates a very large contrast due to both larger hazard footprint and much denser population field.

This confirms that population distribution can dominate final impact metrics even when physical formulas remain unchanged.

### 10.7 Description of expected visual outputs

Static map output (impact_map.png):

- background heatmap represents log-transformed population density/count raster,
- concentric circles represent fireball, blast (20/5/1 psi), and thermal zones,
- detonation point marked at scenario coordinates,
- legend includes zone names and radii.

Interactive map output (impact_map.html, optional):

- web map centered on detonation point,
- clickable/hoverable circle overlays,
- practical for scenario communication in classroom demonstrations.

In urban scenarios, circles overlap high-value raster areas over a broad region, producing large cumulative sums. In low-density scenarios, most circles intersect weakly populated cells, resulting in much lower totals.

### 10.8 Additional sensitivity observation: altitude influence

The project includes altitude as a blast attenuation parameter through an exponential factor. Even without introducing additional scenario tables, the mathematical trend can be interpreted directly:

- increasing altitude reduces adjusted blast radii,
- reduced blast radii generally decrease populations inside blast-dominated rings,
- thermal radius remains unchanged in the current formulation, so outer exposure can still remain significant depending on location.

In practical interpretation, this creates a model behavior where casualty composition can shift across rings when altitude changes. At low altitude, high-overpressure rings can contribute relatively more. At higher altitude, their contribution declines, and the thermal ring can represent a larger share of the total estimated casualties, especially in dense areas.

This sensitivity is important because it shows how a single parameter can alter not only total impact magnitude but also the internal structure of impact across severity levels. For emergency planning coursework, this insight is often more informative than one absolute number, since response priorities may differ depending on whether severe inner rings or broad lower-intensity outer rings dominate.

### 10.9 Cross-scenario synthesis indicators

To improve comparability between scenarios, additional normalized indicators can be defined.

Indicator A: affected-population amplification ratio between two scenarios $a$ and $b$:

$$
\Gamma_{pop}(a,b)=\frac{N_a}{N_b}
$$

Indicator B: casualty amplification ratio:

$$
\Gamma_{cas}(a,b)=\frac{C_a}{C_b}
$$

Indicator C: casualty intensity among affected population:

$$
I_c=\frac{C}{N}
$$

Using totals already reported:

- urban yield amplification (S2 versus S1):
  $\Gamma_{pop}\approx5.90$, $\Gamma_{cas}\approx4.43$.
- density amplification at equal yield (S1 versus S3):
  $\Gamma_{pop}\approx110.05$, $\Gamma_{cas}\approx111.43$.

These normalized metrics are useful for report-level interpretation because they reduce dependence on absolute scale and emphasize relative system behavior. In classroom evaluation, they also facilitate comparison between student groups that may use different datasets or parameter ranges.

Finally, the scenario set demonstrates a fundamental lesson in risk modeling: hazard scaling and exposure distribution interact multiplicatively. Large physical radii do not automatically imply catastrophic human impact unless they intersect dense exposed assets.

## 11. Discussion

### 11.1 Interpretation of results

The simulation behavior is coherent with first-order hazard-exposure logic.

1. Increasing yield expands all radii nonlinearly according to power exponents.
2. Expanded radii increase potentially affected area.
3. Final impact depends strongly on where circles fall relative to population concentration.

The urban versus low-density contrast is especially informative for risk analysis teaching. It demonstrates that hazard intensity alone does not determine impact; spatial exposure is a critical multiplier.

### 11.2 Accuracy and limitations

The model is useful for comparative trends but not for exact casualty forecasting. Accuracy limitations include:

- empirical coefficients not locally calibrated,
- deterministic damage factors with no uncertainty intervals,
- no building-vulnerability classes,
- no shielding from topography or dense structures,
- no temporal population mobility,
- no secondary effects (fire propagation, infrastructure cascade),
- no fallout plume modeling.

Therefore, numeric outputs should be interpreted as scenario indicators and not operational predictions.

### 11.3 Sensitivity and uncertainty insight

The results suggest different sensitivity regimes:

- in very low-density regions, even large yield increases can produce moderate absolute casualties,
- in dense regions, modest parameter changes can strongly affect totals,
- outer rings can dominate total affected population due to area growth with radius.

A robust extension would use Monte Carlo sampling over coefficients and damage factors to produce confidence intervals instead of single-point estimates.

### 11.4 Ethical framing

This project is strictly framed for scientific education, preparedness analysis, and humanitarian risk understanding. The study avoids any guidance related to weapon development or harmful operational use.

### 11.5 Threats to validity

For academic completeness, it is useful to state explicit threats to validity in three categories.

Internal validity threats:

- coefficient choices are fixed and may not represent all contexts,
- deterministic damage factors may compress true variability,
- ring-based simplification may mask local spatial heterogeneity.

External validity threats:

- conclusions are based on one regional sample raster,
- transfer to other regions depends on data quality and demographic structure,
- different spatial resolutions can alter small-radius integration outcomes.

Construct validity threats:

- estimated casualties are model proxies, not observed outcomes,
- environmental impact is represented as exposure footprint, not measured ecological response,
- omitted mechanisms (fallout, weather, infrastructure cascade) reduce realism for operational forecasting.

Despite these limitations, the project remains valid for its intended purpose: comparative scientific simulation in a university environment. The key is disciplined interpretation: treat outputs as structured evidence for sensitivity analysis, not as deterministic real-world prediction.

## 12. Conclusion

This report presented a complete simulation framework for estimating human and environmental impacts of a hypothetical nuclear explosion under varying parameters. The work integrates mathematical modeling, geospatial data processing, software architecture, and scenario analysis into one coherent academic pipeline.

The implementation demonstrates that:

- simplified physical equations can produce consistent first-order hazard zones,
- GeoTIFF population integration provides location-sensitive exposure estimates,
- scenario comparison reveals strong dependence on both yield and population density,
- modular design supports reproducibility and future extension.

In urban scenarios, modeled impacts are substantially larger than in low-density scenarios for identical physical inputs, highlighting the decisive role of exposure distribution. Despite simplifications, the framework is technically robust for coursework in modeling and simulation and offers a clear basis for advanced future development.

## 13. Future Work

Priority improvements for next project iterations are listed below.

1. Probabilistic modeling:
- add uncertainty intervals through Monte Carlo sampling of coefficients and damage factors.

2. Enhanced vulnerability modeling:
- include vulnerability classes by building type and occupancy.

3. Dynamic exposure:
- incorporate time-of-day mobility patterns (day/night population shifts).

4. Advanced geophysics:
- add optional modules for terrain modifiers and meteorological influence.

5. Environmental extension:
- include ethically bounded, high-level fallout dispersion estimation for preparedness analysis.

6. UI evolution:
- evaluate migration path to PyQt for advanced interface ergonomics while preserving current modular backend.

7. Validation pathway:
- benchmark modeled trends against open historical or published reference cases.

8. Decision-support metrics:
- integrate additional indicators (hospital load proxy, emergency access time, infrastructure proximity).

## Appendix A: Reproducibility protocol

This appendix summarizes a practical protocol for reproducing reported results in an academic lab environment.

Step 1: environment preparation.

- use a dedicated Python virtual environment,
- install dependencies from requirements,
- verify raster file availability.

Step 2: scenario execution.

- run CLI scenarios with explicit parameters,
- store outputs in structured folders,
- keep one JSON file per scenario.

Step 3: consistency checks.

- verify effect-radii monotonic ordering,
- verify non-negative ring populations,
- verify totals equal expected aggregate definitions.

Step 4: reporting pipeline.

- transfer scenario totals and ring values into report tables,
- cross-check map radii labels against JSON values,
- include assumptions and excluded effects explicitly.

This protocol promotes transparency and reduces reporting errors by separating computation, verification, and presentation phases.

## Appendix B: Suggested evaluation rubric for academic defense

For oral presentation and project defense, the following rubric can be used.

Criterion 1: scientific clarity.

- Are equations stated correctly?
- Are assumptions explicit?
- Is the interpretation aligned with model scope?

Criterion 2: software quality.

- Is architecture modular and readable?
- Are inputs validated?
- Are outputs reproducible and structured?

Criterion 3: scenario analysis depth.

- Are scenarios sufficiently contrasted?
- Are both absolute and relative indicators discussed?
- Is uncertainty acknowledged?

Criterion 4: ethical responsibility.

- Is the work framed for risk analysis and preparedness only?
- Are misuse-relevant details excluded?
- Are humanitarian and policy-learning objectives clear?

Criterion 5: communication quality.

- Are tables clear and correctly labeled?
- Are maps interpretable?
- Is the conclusion evidence-based?

Using a rubric helps evaluate not only numerical outputs but also methodological rigor and responsible scientific communication.

## References

1. Glasstone, S., and Dolan, P. J. *The Effects of Nuclear Weapons*. U.S. Department of Defense and U.S. Department of Energy, 1977.
2. WorldPop Project. https://www.worldpop.org/
3. NASA SEDAC. Gridded Population of the World (GPW). https://sedac.ciesin.columbia.edu/data/collection/gpw-v4
4. Rasterio Documentation. https://rasterio.readthedocs.io/
5. NumPy Documentation. https://numpy.org/doc/
6. Matplotlib Documentation. https://matplotlib.org/stable/
