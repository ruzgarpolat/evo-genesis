# 🧬 EVO Genesis — Artificial Life & Neuroevolution Platform

> **"Not programming organisms directly, but designing the ecological conditions under which intelligence and cooperation emerge."**

**EVO Genesis** is a modular 2D artificial life and neuroevolution research simulator built from scratch in Python. Autonomous digital agents perceive their environment via directional sensors, process decisions through an evolvable **Feed-Forward Artificial Neural Network (ANN)**, and adapt across generations via **Genetic Algorithms (Elitism + Gaussian Mutation)**.

---

## 🎯 Core Research Question & Stag Hunt Dilemma

Can complex cooperative behaviors emerge spontaneously without hardcoded rules?

- **Prototype 1 (Individual Foraging):** Agents start with completely randomized neural weights. Under thermodynamic energy decay, natural selection evolves efficient autonomous food-seeking behavior within generations.
- **Prototype 2 (Emergent Cooperation / Stag Hunt):** Introduces `HeavyFood` (Purple Resources) requiring **simultaneous coordination of at least 2 agents** to break down. By calibrating ecological scarcity (reducing individual green food availability while increasing collective payoff), agents evolve co-foraging and synchronization without hardcoded steering.

---

## 📊 Experimental Results (Headless Multi-Seed Validation)

Evaluated across multiple independent random seeds in headless batch mode (`15 Generations`, `54,000+ Simulation Steps`):

| Metric | Early Generations (Gen 1–5) | Late Generations (Gen 11–15) | Improvement |
| :--- | :---: | :---: | :---: |
| **Cooperative Events (Coop Kills / Gen)** | 7.27 | 22.80 | **+213.8%** |
| **Average Food Consumed / Agent** | 4.97 | 12.17 | **+145.0%** |
| **Population Extinction Rate** | 0% | 0% | **Stable** |

---

## 🏗️ Modular Architecture

```text
EVO_Genesis/
├── main.py                  # Pygame real-time visualizer, HUD & FOV overlays
├── run_headless.py          # High-speed headless simulation runner for batch tests
├── requirements.txt         # Project dependencies
└── src/
    ├── config.py            # Ecosystem, physics, and evolutionary hyperparameters
    ├── environment.py       # Food, HeavyFood (cooperation anchor + beacon), Particles
    ├── brain.py             # From-scratch Feed-Forward ANN & Gaussian mutation
    ├── agent.py             # 10-input sensory raycasting, kinematics, and metabolism
    └── world.py             # Simulation engine, selection, elitism & generation loop
```

### Technical Highlights
- **Zero-Framework Neural Engine:** Forward-pass matrix operations, `tanh` / `sigmoid` activations, and Gaussian weight perturbation ($\mu=0, \sigma=0.25$) implemented directly without black-box ML wrappers.
- **10-Input Sensory Vector:** Normalizes closest normal/heavy food distance & angle, neighbor proximity, neighbor-at-heavy-food signal, remaining energy, wall proximity, and velocity.
- **Strict Separation of Concerns:** Simulation physics (`world.py`) is decoupled from rendering (`main.py`), enabling deterministic headless experimentation.

---

## 🚀 Getting Started

### 1. Installation
```bash
git clone https://github.com/<your-username>/evo-genesis.git
cd evo-genesis
pip install -r requirements.txt
```

### 2. Run Visual Simulation (Pygame GUI)
```bash
python main.py
```
**Keyboard Controls:**
- `SPACE`: Pause / Resume simulation
- `1`, `2`, `5`: Simulation speed multiplier (`1x`, `2x`, `5x`)
- `V`: Toggle sensory FOV cones & target lock rays

### 3. Run Headless Evolution Benchmark
```bash
python run_headless.py
```

---

## 🛣️ Roadmap
- [x] **Phase 1–3:** 2D Physics Engine, Feed-Forward ANN, Elitism & Gaussian Mutation *(Prototype 1)*
- [x] **Phase 4:** HeavyFood Cooperation Mechanics & Stag Hunt Calibration *(Prototype 2)*
- [ ] **Phase 5:** Evolutionary Memory (Recurrent states) & Emergent Signal Communication
- [ ] **Phase 6:** Social Learning & Cross-Population Encounter Arena

---

## 👥 Authors
- **Rüzgar Polat** — *Computer Engineering* (Ecosystem, Physics Engine, Visualization & Telemetry)
- **Sogand Mola** — *Computer Engineering* (Neuroevolution, ANN Architecture, Experiments & Statistical Analysis)
