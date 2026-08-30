Bilkul — **exact link** `https://urban-heat-optimizer.netlify.app/` use kar raha hoon. Baaki content mein koi change nahi.

# Urban Heat Intervention Optimizer — Phoenix, AZ

> **An AI-driven decision-support tool that tells a city where to spend its limited heat-mitigation budget, what intervention to build there, and why — built on real hyperlocal data from the FortyGuard Temperature API.**

**Live Demo:** [https://urban-heat-optimizer.netlify.app/](https://urban-heat-optimizer.netlify.app/)

---

## The Problem

Phoenix faces life-threatening summer heat every year. Cities have real but limited budgets for cooling infrastructure — **trees, cool roofs, shade structures, and pocket green spaces** — and no rigorous way to decide where that money does the most good.

**FortyGuard provides raw hyperlocal heat intelligence; this project builds the decision layer on top of it.**

---

## The Core Insight

Naively ranking locations by raw measured temperature is misleading: two collection days can have very different overall heat intensity, so a location measured on a hotter day looks structurally worse than it is — even with an identical built environment to a cooler-day location.

We discovered this confound in our own data, comparing an **Aug 20 batch vs. an Aug 21 batch** of locations, and corrected for it by scoring every location against its own collection day's city-wide average (**"heat anomaly"**) rather than an absolute value.

---

## What We Built

### 1. Data Collection

**29 real Phoenix-metro locations**, pulled from FortyGuard's `Create Heatmap` (TCM + persistence analytics) and `Environmental Parameters` endpoints, across two collection days.

### 2. Feature Engineering

Building / green-cover / road coverage per location, computed offline from **OpenStreetMap** using the Geofabrik regional extract + `pyrosm` to stay independent of the public Overpass API, which we found blocks cloud/datacenter traffic.

### 3. Validated ML Model

**Linear Regression** predicting day-controlled heat anomaly from elevation and green cover.

* **R²:** 0.608
* **MAE:** 0.25°C
* **Validation:** Leave-One-Out Cross-Validation
* **Sample size:** n = 29

We tried and honestly rejected several other framings first — predicting raw persistence and raw TCM without day-control — that did not validate. These experiments are documented in `dataset_and_intervention_logic.py`.

### 4. Intervention Mapping

Four intervention types:

* 🌳 Trees
* 🌿 Pocket green space
* 🏢 Cool roofs
* 🏗️ Shade structures

Cost/benefit estimates are explicitly labeled **Modeled** — derived from our own regression coefficient — or **Assumed** — order-of-magnitude literature estimates.

**We never present an assumption as a finding.**

### 5. Budget Optimizer

A **greedy cost-effectiveness allocator** that funds the best `(location, intervention)` pairs within a budget, benchmarked against a naive **"fund the hottest locations first"** baseline.

### 6. Interactive Live App

The live application includes:

* Budget slider
* Side-by-side baseline-vs-optimized comparison
* Interactive map
* Leaflet + OpenStreetMap tiles
* No map API key required
* Click-through **"Why this location?"** explanations
* Full data provenance

---

## Honest Results

At a **$2,000,000 annual budget**, the optimized allocation delivers **~94% more total cooling benefit** than the naive baseline for the same money — not because the model is more sophisticated, but because it corrects the specific, provable weather-day bias described above.

> **This is a 29-location pilot, not a validated citywide model.**

The optimizer uses a simple greedy allocation rather than a formal integer program, and two of the four intervention types rely on literature-based assumptions rather than our own regression.

Both limitations are documented **in-app and in the code.**

---

## Repository Contents

| File                                | What it is                                                                                                                              |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| `index.html`                        | The full interactive live app — data, model, optimizer, map, and UI; self-contained with no build step                                  |
| `dataset_and_intervention_logic.py` | The 29-location dataset, day-demeaning logic, and intervention cost/benefit model in plain Python; mirrors the JS logic in `index.html` |
| `video_script.md`                   | Presentation video script/storyboard                                                                                                    |

---

## Tech Stack

**Data & Intelligence**

* FortyGuard Temperature API
* OpenStreetMap
* Geofabrik
* pyrosm

**Machine Learning & Analysis**

* scikit-learn
* Linear Regression
* Leave-One-Out Cross-Validation (LOOCV)
* pandas
* geopandas

**Application**

* Vanilla JavaScript
* Leaflet.js
* OpenStreetMap tiles
* Single static HTML file
* No framework
* No build step

---

## AI Tool Disclosure

Built in collaboration with **Claude (Anthropic)** — used for:

* FortyGuard API guidance
* Data validation and debugging
* ML model selection and validation
* Building the interactive web application

See the submission form for full disclosure.

---

## Live Demo

**Try the deployed application:**

[https://urban-heat-optimizer.netlify.app/](https://urban-heat-optimizer.netlify.app/)
