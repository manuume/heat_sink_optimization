# 🔥 AI-Driven Heat Sink Design Optimization

![Python](https://img.shields.io/badge/Python-3.11%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Complete-brightgreen)

An end-to-end pipeline that combines **Finite Element Method (FEM) thermal simulation**, **Machine Learning surrogate modeling**, and **Genetic Algorithm optimization** to discover optimal heat sink geometries that minimize maximum operating temperature.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Pipeline Stages](#pipeline-stages)
- [Getting Started](#getting-started)
- [Results](#results)
- [Tech Stack](#tech-stack)
- [License](#license)

---

## Overview

Designing an efficient heat sink is a computationally expensive problem — each Finite Element simulation can take significant time. This project tackles that by building an **ML surrogate model** that predicts thermal performance in milliseconds instead of minutes, enabling rapid exploration of the design space via a **Genetic Algorithm** optimizer.

### Key Workflow

1. **Simulate** — Run thousands of FEM thermal simulations across randomized heat sink geometries.
2. **Learn** — Train a LightGBM regression model to predict max temperature from design parameters.
3. **Optimize** — Use a Genetic Algorithm to find the design that minimizes predicted temperature.
4. **Verify** — Validate the AI-optimized design against a full physics simulation.

---

## Architecture

```
┌────────────────────┐     ┌──────────────────────┐     ┌─────────────────┐
│  Geometry Creation │────▶│  FEM Thermal Solver   │────▶│  Dataset (CSV)  │
│  (Gmsh)            │     │  (scikit-fem)         │     │  5000 samples   │
└────────────────────┘     └──────────────────────┘     └────────┬────────┘
                                                                  │
                                                                  ▼
                                                         ┌────────────────┐
                                                         │  ML Surrogate  │
                                                         │  (LightGBM)    │
                                                         └───────┬────────┘
                                                                 │
                                                                 ▼
                                                         ┌────────────────┐
                                                         │  Optimization  │
                                                         │  (Genetic Alg) │
                                                         └───────┬────────┘
                                                                 │
                                                                 ▼
                                                         ┌────────────────┐
                                                         │  Verification  │
                                                         │  (FEM re-run)  │
                                                         └────────────────┘
```

---

## Project Structure

```
heat_sink_optimization/
│
├── create_heatsink.py    # Parametric heat sink geometry builder (Gmsh)
├── run_simulation.py     # FEM thermal simulation solver (scikit-fem)
├── test_solver.py        # Standalone solver test on a single mesh
├── data_generate.py      # Batch simulation runner — generates training dataset
├── heatsink_data.csv     # Generated simulation dataset (5000 samples)
├── model_train.py        # ML surrogate model training (LightGBM)
├── model.joblib          # Serialized trained model
├── optimize.py           # Genetic Algorithm optimizer for design parameters
├── verify.py             # Validates optimized design against full FEM simulation
│
├── requirements.txt      # Python dependencies
├── LICENSE               # MIT License
└── .gitignore
```

---

## Pipeline Stages

### 1. Geometry Creation (`create_heatsink.py`)

Creates a parametric 2D heat sink geometry using **Gmsh**. The heat sink consists of a rectangular base with evenly spaced rectangular fins. Configurable parameters:

| Parameter         | Description                 | Range           |
|-------------------|-----------------------------|-----------------|
| `fin_height`      | Height of cooling fins      | 0.02 – 0.08 m  |
| `fin_thickness`   | Width of each fin           | 0.002 – 0.01 m |
| `num_fins`        | Number of fins on the base  | 2 – 10          |
| `base_width`      | Width of the heat sink base | Fixed: 0.1 m    |
| `base_height`     | Height of the base plate    | Fixed: 0.01 m   |

### 2. FEM Thermal Simulation (`run_simulation.py`)

Solves the 2D steady-state heat conduction equation using **scikit-fem** (Finite Element Method):

- **Material**: Aluminum (k = 205 W/m·K)
- **Boundary Conditions**:
  - Bottom face: Heat flux input (q = 100,000 W/m²)
  - Fin surfaces: Convective cooling (h = 150 W/m²·K)
- **Output**: Maximum temperature across the domain

### 3. Dataset Generation (`data_generate.py`)

Runs **5,000 randomized simulations** across the parameter space, saving each set of input parameters and resulting max temperature to `heatsink_data.csv`.

> ⏱️ **Note:** This step is time-intensive. Expect it to take **several hours** depending on your hardware.

### 4. Surrogate Model Training (`model_train.py`)

Trains a **LightGBM** regression model to predict `max_temperature` from three design parameters (`fin_height`, `fin_thickness`, `num_fins`):

- **Algorithm**: LightGBM with L1 regression objective
- **Validation**: 80/20 train-test split with early stopping (patience: 100 rounds)
- **Metric**: Mean Absolute Error (MAE)
- **Output**: Serialized model at `model.joblib`

### 5. Design Optimization (`optimize.py`)

Uses a **Genetic Algorithm** (via `geneticalgorithm` library) to minimize the predicted temperature by searching the design parameter space. The ML model acts as a fast proxy for the full simulation, making it feasible to evaluate thousands of candidate designs.

### 6. Verification (`verify.py`)

Validates the AI-optimized design by re-running the full FEM physics simulation and comparing the actual temperature against the ML prediction. A difference of less than 2 K (within model MAE) is considered a successful verification.

---

## Getting Started

### Prerequisites

- Python 3.11+
- [Gmsh](https://gmsh.info/) (for geometry and meshing)

### Installation

```bash
# Clone the repository
git clone https://github.com/manuume/heat_sink_optimization.git
cd heat_sink_optimization

# Create a virtual environment
python -m venv heat_sink
heat_sink\Scripts\activate   # Windows
# source heat_sink/bin/activate  # Linux/macOS

# Install dependencies
pip install -r requirements.txt
```

### Running the Full Pipeline

```bash
# Step 1: Generate the mesh (optional standalone test)
python create_heatsink.py -nopopup

# Step 2: Test the FEM solver
python test_solver.py

# Step 3: Generate the simulation dataset (⏱️ takes several hours — 5000 runs)
python data_generate.py

# Step 4: Train the ML surrogate model
python model_train.py

# Step 5: Optimize the design using Genetic Algorithm
python optimize.py

# Step 6: Verify the optimized design against simulation
python verify.py
```

---

## Results

- **Dataset**: 5,000 simulated heat sink configurations
- **ML Model MAE**: ~1–2 K (actual vs. predicted max temperature)
- **Optimized Design**: Achieves minimum predicted temperature with the following fin geometry:

| Parameter         | Optimized Value |
|-------------------|-----------------|
| Fin Height        | 0.0730 m        |
| Fin Thickness     | 0.0099 m        |
| Number of Fins    | 9               |

> ✅ The optimized design was successfully verified against a full FEM re-simulation, with the actual vs. predicted temperature difference falling within the model's MAE of ~1–2 K.

---

## Tech Stack

| Component           | Technology                              |
|---------------------|-----------------------------------------|
| Geometry & Meshing  | Gmsh                                    |
| FEM Solver          | scikit-fem                              |
| Surrogate Model     | LightGBM                                |
| Optimizer           | Genetic Algorithm (`geneticalgorithm`)  |
| Visualization       | Matplotlib                              |
| Data Processing     | NumPy, Pandas                           |

---

## License

This project is licensed under the **MIT License** — see [LICENSE](LICENSE) for details.

**Copyright © 2026 Manohar**
