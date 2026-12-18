# GENESIS MVP

Non-learning, non-evolutionary substrate for the GENESIS artificial-life project.

## Scope

This implementation contains:

- 100 organisms by default
- continuous 2D toroidal world
- 25 stationary food sources
- fixed physical traits: movement speed, movement energy cost, sensory range
- two scalar food-signal sensors
- one shared deterministic controller
- movement and energy metabolism
- automatic food consumption
- death by energy depletion
- deterministic seeded runs
- raw per-tick and per-organism telemetry

It deliberately does **not** contain reproduction, inheritance, mutation, evolution, learning, RL, memory, social learning, or additional environmental systems.

## Run

From this directory:

```bash
python run.py --seed 42 --ticks 1500 --output output/run_42
```

The run produces:

- `organisms.csv`: initial traits, initial state, final state, survival/death and food totals
- `timeseries.csv`: per-tick position, energy, sensor signals, steering and alive state
- `config.json`: exact configuration and seed used for the run

## Trait initialization

The specification requires different combinations of the three traits but does not prescribe a distribution. The MVP uses independent uniform sampling across each specified range. This is an explicit implementation choice and can be changed centrally in `genesis/config.py` later without changing the simulation mechanics.

## Tick order

Each tick uses a read/compute/write structure:

1. Sense all alive organisms from the same world state.
2. Compute all controller actions.
3. Move all organisms.
4. Apply metabolism/movement cost.
5. Resolve food consumption simultaneously.
6. Apply death.
7. Record telemetry.

Food competition is resolved independently of organism iteration order. A sole claimant gets all energy; exact multi-organism claimants split the food equally.
