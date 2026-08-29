Urban Heat Intervention Optimizer — Phoenix, AZ
An AI-driven decision-support tool that tells a city where to spend its limited
heat-mitigation budget, what intervention to build there, and why — built on
real hyperlocal data from the FortyGuard Temperature API.
Live demo: https://stately-kataifi-038d38.netlify.app
---
The problem
Phoenix faces life-threatening summer heat every year. Cities have real but limited
budgets for cooling infrastructure (trees, cool roofs, shade structures, pocket green
spaces) — and no rigorous way to decide where that money does the most good.
FortyGuard provides raw hyperlocal heat intelligence; this project builds the
decision layer on top of it.
The core insight
Naively ranking locations by raw measured temperature is misleading: two collection
days can have very different overall heat intensity, so a location measured on a
hotter day looks structurally worse than it is — even with an identical built
environment to a cooler-day location. We discovered this confound in our own data
(comparing an Aug 20 batch vs. an Aug 21 batch of locations) and corrected for it by
scoring every location against its own collection day's city-wide average
("heat anomaly") rather than an absolute value.
What we built
Data collection — 29 real Phoenix-metro locations, pulled from FortyGuard's
`Create Heatmap` (tcm + persistence analytics) and `Environmental Parameters`
endpoints, across two collection days.
Feature engineering — building / green-cover / road coverage per location,
computed offline from OpenStreetMap (Geofabrik regional extract + `pyrosm`) to
stay independent of the public Overpass API, which we found blocks cloud/datacenter
traffic.
Validated ML model — Linear Regression predicting day-controlled heat anomaly
from elevation and green cover. R² = 0.608, MAE = 0.25°C (Leave-One-Out
Cross-Validation, n=29). We tried and honestly rejected several other framings
first (predicting raw persistence, raw TCM without day-control) that did not
validate — documented in `dataset_and_intervention_logic.py`.
Intervention mapping — four intervention types (trees, pocket green space,
cool roofs, shade structures) with cost/benefit estimates explicitly labeled
Modeled (derived from our own regression coefficient) or Assumed
(order-of-magnitude literature estimates) — we never present an assumption as a
finding.
Budget optimizer — a greedy cost-effectiveness allocator that funds the best
(location, intervention) pairs within a budget, benchmarked against a naive
"fund the hottest locations first" baseline.
Interactive live app — budget slider, side-by-side baseline-vs-optimized
comparison, an interactive map (Leaflet + OpenStreetMap tiles, no API key), and
click-through "why this location" explanations with full data provenance.
Honest results
At a $2,000,000 annual budget, the optimized allocation delivers ~94% more total
cooling benefit than the naive baseline for the same money — not because the model
is more sophisticated, but because it corrects the specific, provable weather-day
bias described above.
This is a 29-location pilot, not a validated citywide model. The optimizer uses a
simple greedy allocation rather than a formal integer program, and two of the four
intervention types rely on literature-based assumptions rather than our own
regression. Both limitations are documented in-app and in the code.
Repo contents
File	What it is
`index.html`	The full interactive live app (data, model, optimizer, map, UI — self-contained, no build step)
`dataset_and_intervention_logic.py`	The 29-location dataset, day-demeaning logic, and intervention cost/benefit model, in plain Python (mirrors the JS logic in `index.html`)
`video_script.md`	Presentation video script/storyboard
Tech stack
FortyGuard Temperature API · OpenStreetMap / Geofabrik / pyrosm · scikit-learn
(Linear Regression, LOOCV) · pandas / geopandas · vanilla JS + Leaflet.js (no
framework, no build step — single static HTML file)
AI tool disclosure
Built in collaboration with Claude (Anthropic) — used for FortyGuard API guidance,
data validation and debugging, ML model selection/validation, and building the
interactive web application. See submission form for full disclosure.
