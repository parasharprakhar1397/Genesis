# GENESIS
### A World of Its Own.

**Artificial Life · Digital Organisms · Computational Worlds**

What if life could exist inside a computer?

Not as a collection of animations or characters following predetermined scripts, but as digital organisms inhabiting a world of their own.

A world with resources, constraints, interactions and consequences. A world where organisms must find their way through existence, compete for resources and survive.

GENESIS is an attempt to build that world.

The ambition is to create an environment in which artificial organisms can exist independently, develop behaviours, adapt, reproduce, evolve and eventually give rise to increasingly complex forms of digital life.

Not everything about such a world should be predetermined.

Sometimes, the most interesting question is not what we can make happen, but what happens when we let it happen.

---

## THE WORLD

Every living thing needs somewhere to exist.

GENESIS begins with a continuous two-dimensional world. It has physical boundaries, limited resources and organisms that must navigate their surroundings to survive.

The current environment features:

- A continuous 2D toroidal world.
- A population of 100 digital organisms.
- 25 stationary food sources.
- Limited energy reserves.
- Resource consumption and replacement.
- Movement, perception and environmental interaction.
- A finite simulation lifecycle.

The world wraps around itself. An organism travelling beyond one boundary reappears on the opposite side.

Food is finite. Energy is limited. Survival is not guaranteed.

---

## THE INHABITANTS

The world is populated by digital organisms.

Each organism possesses physical characteristics that influence how it interacts with its environment.

| Characteristic | Description |
|---|---|
| Movement speed | How quickly an organism travels |
| Movement energy cost | Energy required for movement |
| Sensory range | How far an organism can detect food |

Organisms begin with an energy reserve and must acquire resources to replenish it.

They possess two directional food sensors, allowing them to perceive food signals in their surroundings.

They move, expend energy, consume food and eventually die when their energy reserves are depleted.

Every organism is initialized independently, with its own position, heading and combination of physical traits.

For now, all organisms share the same deterministic controller. Their physical differences influence their interactions with the world, but they do not yet develop independent behavioural strategies.

---

## EXISTENCE

A simulation unfolds through a sequence of discrete ticks.

During each tick:

1. Organisms perceive their surroundings.
2. Their controller determines a movement response.
3. They move through the environment.
4. Energy is expended through movement and metabolism.
5. Food consumption is resolved.
6. Organisms that have exhausted their energy reserves die.

Food sources are replaced after consumption.

When multiple organisms compete for the same food source, proximity determines the outcome. Equally close claimants share the available energy.

The simulation continues until its maximum duration is reached or no living organisms remain.

Every run can be reproduced using the same configuration and random seed.

---

## THE CURRENT WORLD

GENESIS is currently in its foundational MVP stage.

| Property | Default |
|---|---:|
| World dimensions | 100 × 100 |
| Population | 100 |
| Food sources | 25 |
| Starting energy | 100 |
| Energy per food source | 60 |
| Maximum duration | 1,500 ticks |
| Random seed | 42 |

The current implementation establishes the basic mechanics of existence and survival.

It does not yet include learning, memory, reproduction, inheritance, mutation or evolution.

These are possibilities for future versions, not capabilities of the current world.

---

## GETTING STARTED

### Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt`

### Installation

Clone the repository:

```bash
git clone https://github.com/parasharprakhar1397/Genesis.git
cd Genesis
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### Start a simulation

```bash
python run.py
```

Or configure your own run:

```bash
python run.py --seed 42 --ticks 1500 --output output/run_42
```

Available arguments:

| Argument | Description | Default |
|---|---|---|
| `--seed` | Random seed | 42 |
| `--ticks` | Maximum simulation duration | 1500 |
| `--output` | Output directory | `output/run` |

Each completed run produces:

- `organisms.csv`
- `timeseries.csv`
- `config.json`
- `summary.json`

These files contain the recorded state of the simulation and its organisms.

### Run the tests

```bash
python -m pytest -v
```

---

## WHAT COMES NEXT?

The current world is only the beginning.

The larger ambition for GENESIS is to progressively introduce the mechanisms that could allow artificial life to become increasingly sophisticated.

Future possibilities include:

- More complex environmental systems.
- Greater organism autonomy.
- Internal states and memory.
- Learning and behavioural adaptation.
- Reproduction and inheritance.
- Mutation and evolutionary processes.
- Multiple species and inter-organism interactions.
- Collective behaviour.
- Emergent ecosystems and artificial civilizations.

The objective is not to prescribe what these organisms should eventually become.

It is to build a world in which their possibilities can be explored.

---

# A WORLD WAITING TO BE BORN.

**GENESIS**

*Artificial life, in a world of its own.*
