# GENESIS
### A World of Its Own.

**Artificial Life · Digital Organisms · Computational Worlds**

GENESIS is an artificial-life simulation project exploring how digital organisms interact with computational environments and how their behaviours can be shaped by the consequences of those interactions.

The current MVP establishes a continuous two-dimensional world populated by organisms that perceive food signals, move, expend energy, encounter resources, and face survival consequences. Food comes in three categories with different energy outcomes. Organisms update category-specific learned values based on the consequences of consumption, influencing their future consumption decisions.

This is a foundational experimental substrate, not a claim of open-ended intelligence or biological evolution.

---

## Current simulation

### World
- Continuous 2D toroidal world (default 100 × 100).
- Default population of 100 organisms.
- 25 food sources initially.
- Food sources are replaced after consumption.
- Seeded runs for reproducibility.

### Organisms
Each organism has:
- Position, heading and energy reserve.
- Movement speed.
- Movement energy cost.
- Sensory range.
- Two directional food-signal sensors.
- Category-specific learned values and intake/consequence tracking.

All organisms currently share the same deterministic steering controller. Their consumption decisions can differ because they maintain their own learned values for each food category.

### Food categories

| Category | Default energy consequence | Default spawn probability |
|---|---:|---:|
| NORMAL | +10 | 40% |
| POISON | -20 | 30% |
| PREMIUM | +40 | 30% |

The values and probabilities are configurable. Probabilities must be nonnegative and sum to 1.

### Consumption and category learning

When an organism encounters food within the consumption radius, its learned value for that food category influences the probability of consuming it.

The value update uses:

`V_new = V_old + alpha * (energy_consequence - V_old)`

The default learning rate is `alpha = 0.3`. Consumption probability is determined by a threshold-based logistic function for negative learned values. Nonnegative learned values result in a consumption probability of 1.

This is a limited, category-specific value-learning mechanism. It is not a general neural learning system, reinforcement-learning agent, or independent strategy-learning architecture.

---

## Tick lifecycle

During each simulation tick:
1. Living organisms perceive food signals.
2. The shared controller calculates steering responses.
3. Organisms move through the world.
4. Metabolic and movement energy costs are applied.
5. Food encounters and consumption decisions are resolved.
6. Category-specific learned values and energy consequences are updated.
7. Organism deaths and population metrics are recorded.
8. Telemetry is stored.

The simulation stops when the configured maximum tick count is reached or no organisms remain alive.

---

## Telemetry and analysis

Each run writes the following files to its output directory:

| File | Contents |
|---|---|
| `timeseries.csv` | Per-tick organism position, energy, sensor signals, steering and alive state |
| `organisms.csv` | Initial traits, final state, food consumption, energy accounting and category-specific learned values |
| `encounters.csv` | Individual food encounters, decisions, probabilities, learned values and energy consequences |
| `metrics.csv` | Per-tick population, category consumption/pass counts and mean learned values |
| `config.json` | Configuration, seed and completed tick count |
| `summary.json` | Population outcomes, lifespan, trait averages, foraging/energy statistics and food-consumption distribution |

The analysis module classifies organisms into:
- `never_found_food`
- `found_food_but_died`
- `survived`

It also calculates lifespan, physical-trait averages, foraging and energy statistics, and food-consumption distributions. Analysis is read-only with respect to simulation state.

---

## Getting started

### Requirements
- Python 3.10+
- Dependencies in `requirements.txt`

### Installation

```bash
git clone https://github.com/parasharprakhar1397/Genesis.git
cd Genesis
python -m venv .venv
```

Activate the environment, then install dependencies:

```bash
pip install -r requirements.txt
```

### Run a simulation

```bash
python run.py
```

Configure a run:

```bash
python run.py --seed 42 --ticks 1500 --output output/run_42
```

Arguments:
- `--seed`: random seed (default: `42`)
- `--ticks`: maximum simulation duration (default: `1500`)
- `--output`: output directory (default: `output/run`)

### Run tests

```bash
python -m pytest -v
```

---

## Current limitations and future directions

The current MVP does not include:
- Reproduction, inheritance or mutation.
- Evolution across generations.
- Multiple species.
- Organism memory beyond category-specific learned values.
- Neural controllers or independently developed behavioural strategies.
- Biomes, terrain, seasons or spatially varying environmental conditions.
- Organism-driven environmental modification.

These remain possible future research and development directions. The immediate purpose of the MVP is to establish a measurable environment in which organism-environment interactions and survival consequences can be studied.

---

**GENESIS**
*Artificial life, in a world of its own.*
