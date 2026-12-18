from __future__ import annotations

import json
from pathlib import Path
from statistics import mean
from typing import Any


# ---------------------------------------------------------------------------
# Outcome classification
# ---------------------------------------------------------------------------

NEVER_FOUND_FOOD = "never_found_food"
FOUND_FOOD_DIED = "found_food_but_died"
SURVIVED = "survived"


def classify_organism(organism: Any) -> str:
    """Classify an organism into exactly one run outcome group."""
    if organism.alive:
        return SURVIVED

    if organism.food_consumed_count == 0:
        return NEVER_FOUND_FOOD

    return FOUND_FOOD_DIED


def classify_population(organisms: list[Any]) -> dict[str, list[Any]]:
    """Return organisms grouped into the three required outcome categories."""
    groups = {
        NEVER_FOUND_FOOD: [],
        FOUND_FOOD_DIED: [],
        SURVIVED: [],
    }

    for organism in organisms:
        groups[classify_organism(organism)].append(organism)

    return groups


# ---------------------------------------------------------------------------
# Basic statistics
# ---------------------------------------------------------------------------

def _average(values: list[float]) -> float:
    """Return the arithmetic mean, or 0.0 for an empty group."""
    if not values:
        return 0.0
    return mean(values)


def _average_attribute(
    organisms: list[Any],
    attribute: str,
) -> float:
    """Average a direct organism attribute."""
    return _average(
        [float(getattr(organism, attribute)) for organism in organisms]
    )


def _average_trait(
    organisms: list[Any],
    attribute: str,
) -> float:
    """Average a trait attribute across organisms."""
    return _average(
        [
            float(getattr(organism.traits, attribute))
            for organism in organisms
        ]
    )


# ---------------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------------

def organism_lifespan(organism: Any, completed_ticks: int) -> float:
    """
    Determine lifespan using the existing organism state.

    Dead organisms use death_tick.
    Survivors use the completed simulation duration.
    """
    if organism.alive:
        return float(completed_ticks)

    if organism.death_tick is None:
        raise ValueError(
            f"Dead organism {organism.organism_id} has no death_tick."
        )

    return float(organism.death_tick)


def average_lifespan(
    organisms: list[Any],
    completed_ticks: int,
) -> float:
    """Calculate average lifespan for a group."""
    return _average(
        [
            organism_lifespan(organism, completed_ticks)
            for organism in organisms
        ]
    )


# ---------------------------------------------------------------------------
# Trait statistics
# ---------------------------------------------------------------------------

TRAIT_FIELDS = (
    "movement_speed",
    "movement_energy_cost",
    "sensory_range",
)


def trait_averages(organisms: list[Any]) -> dict[str, float]:
    """Calculate average physical traits for a group."""
    return {
        field: _average_trait(organisms, field)
        for field in TRAIT_FIELDS
    }


# ---------------------------------------------------------------------------
# Foraging / energy statistics
# ---------------------------------------------------------------------------

def foraging_averages(organisms: list[Any]) -> dict[str, float]:
    """Calculate average food and energy statistics for a group."""
    return {
        "food_eaten": _average(
            [
                float(organism.food_consumed_count)
                for organism in organisms
            ]
        ),
        "energy_gained": _average(
            [
                float(organism.total_energy_gained)
                for organism in organisms
            ]
        ),
        "energy_spent": _average(
            [
                float(organism.total_energy_spent)
                for organism in organisms
            ]
        ),
    }


# ---------------------------------------------------------------------------
# Food consumption distribution
# ---------------------------------------------------------------------------

FOOD_DISTRIBUTION_BINS = (
    "0",
    "1",
    "2",
    "3",
    "4-5",
    "6-10",
    "11-15",
    "16-20",
    "21+",
)


def food_distribution(organisms: list[Any]) -> dict[str, int]:
    """Count organisms in each required food-consumption bin."""
    distribution = {label: 0 for label in FOOD_DISTRIBUTION_BINS}

    for organism in organisms:
        count = organism.food_consumed_count

        if count == 0:
            distribution["0"] += 1
        elif count == 1:
            distribution["1"] += 1
        elif count == 2:
            distribution["2"] += 1
        elif count == 3:
            distribution["3"] += 1
        elif 4 <= count <= 5:
            distribution["4-5"] += 1
        elif 6 <= count <= 10:
            distribution["6-10"] += 1
        elif 11 <= count <= 15:
            distribution["11-15"] += 1
        elif 16 <= count <= 20:
            distribution["16-20"] += 1
        else:
            distribution["21+"] += 1

    return distribution


# ---------------------------------------------------------------------------
# Complete analysis
# ---------------------------------------------------------------------------

def analyze_simulation(simulation: Any) -> dict[str, Any]:
    """
    Produce a complete read-only summary of a completed simulation.

    This function does not modify simulation state.
    """
    organisms = list(simulation.organisms)
    completed_ticks = simulation.tick
    config = simulation.config

    groups = classify_population(organisms)

    survivors = groups[SURVIVED]
    never_found_food = groups[NEVER_FOUND_FOOD]
    found_food_died = groups[FOUND_FOOD_DIED]

    total_organisms = len(organisms)
    survivor_count = len(survivors)
    death_count = total_organisms - survivor_count

    # Sanity checks for the required mutually-exclusive outcome groups.
    group_total = (
        len(never_found_food)
        + len(found_food_died)
        + len(survivors)
    )

    if group_total != total_organisms:
        raise AssertionError(
            "Outcome group counts do not sum to total organisms."
        )

    distribution = food_distribution(organisms)

    if sum(distribution.values()) != total_organisms:
        raise AssertionError(
            "Food distribution counts do not sum to total organisms."
        )

    summary = {
        "run": {
            "seed": config.random_seed,
            "completed_ticks": completed_ticks,
            "total_organisms": total_organisms,
            "survivors": survivor_count,
            "deaths": death_count,
        },
        "food_outcomes": {
            "never_found_food": len(never_found_food),
            "found_food_but_died": len(found_food_died),
            "survived": len(survivors),
        },
        "lifespan": {
            "all_organisms": average_lifespan(
                organisms,
                completed_ticks,
            ),
            "never_found_food": average_lifespan(
                never_found_food,
                completed_ticks,
            ),
            "found_food_but_died": average_lifespan(
                found_food_died,
                completed_ticks,
            ),
            "survivors": average_lifespan(
                survivors,
                completed_ticks,
            ),
        },
        "traits": {
            "all_organisms": trait_averages(organisms),
            "survivors": trait_averages(survivors),
            "never_found_food": trait_averages(never_found_food),
            "found_food_but_died": trait_averages(found_food_died),
        },
        "foraging_energy": {
            "all_organisms": foraging_averages(organisms),
            "survivors": foraging_averages(survivors),
            "never_found_food": foraging_averages(never_found_food),
            "found_food_but_died": foraging_averages(found_food_died),
        },
        "food_distribution": distribution,
    }

    return summary


# ---------------------------------------------------------------------------
# Terminal output
# ---------------------------------------------------------------------------

def _fmt(value: float, decimals: int = 2) -> str:
    return f"{value:.{decimals}f}"


def _print_trait_group(
    label: str,
    values: dict[str, float],
) -> None:
    print(
        f"{label:<24}"
        f"{_fmt(values['movement_speed'], 4):>12}"
        f"{_fmt(values['movement_energy_cost'], 4):>14}"
        f"{_fmt(values['sensory_range'], 4):>14}"
    )


def _print_foraging_group(
    label: str,
    values: dict[str, float],
) -> None:
    print(
        f"{label:<24}"
        f"{_fmt(values['food_eaten']):>12}"
        f"{_fmt(values['energy_gained']):>14}"
        f"{_fmt(values['energy_spent']):>14}"
    )


def print_summary(summary: dict[str, Any]) -> None:
    """Print the run summary in a concise human-readable format."""
    run = summary["run"]
    outcomes = summary["food_outcomes"]
    lifespan = summary["lifespan"]
    traits = summary["traits"]
    foraging = summary["foraging_energy"]
    distribution = summary["food_distribution"]

    print()
    print("GENESIS RUN COMPLETE")
    print("====================")
    print()

    print("RUN")
    print("---")
    print(f"Seed: {run['seed']}")
    print(f"Ticks: {run['completed_ticks']}")
    print(f"Organisms: {run['total_organisms']}")
    print()

    print("SURVIVAL")
    print("--------")
    print(f"Survivors: {run['survivors']}")
    print(f"Deaths: {run['deaths']}")
    print()

    print("FOOD OUTCOMES")
    print("-------------")
    print(f"Never found food: {outcomes['never_found_food']}")
    print(f"Found food but died: {outcomes['found_food_but_died']}")
    print(f"Survived: {outcomes['survived']}")
    print()

    print("LIFESPAN")
    print("--------")
    print(f"All organisms: {_fmt(lifespan['all_organisms'])}")
    print(
        f"Never found food: "
        f"{_fmt(lifespan['never_found_food'])}"
    )
    print(
        f"Found food, died: "
        f"{_fmt(lifespan['found_food_but_died'])}"
    )
    print(f"Survivors: {_fmt(lifespan['survivors'])}")
    print()

    print("TRAITS")
    print("------")
    print(
        f"{'Group':<24}"
        f"{'Speed':>12}"
        f"{'Movement cost':>14}"
        f"{'Sensory range':>14}"
    )

    _print_trait_group("All", traits["all_organisms"])
    _print_trait_group("Survivors", traits["survivors"])
    _print_trait_group("Never found food", traits["never_found_food"])
    _print_trait_group(
        "Found food, died",
        traits["found_food_but_died"],
    )
    print()

    print("FORAGING / ENERGY")
    print("-----------------")
    print(
        f"{'Group':<24}"
        f"{'Food eaten':>12}"
        f"{'Energy gained':>14}"
        f"{'Energy spent':>14}"
    )

    _print_foraging_group("All", foraging["all_organisms"])
    _print_foraging_group("Survivors", foraging["survivors"])
    _print_foraging_group(
        "Never found food",
        foraging["never_found_food"],
    )
    _print_foraging_group(
        "Found food, died",
        foraging["found_food_but_died"],
    )
    print()

    print("FOOD DISTRIBUTION")
    print("-----------------")
    for label, count in distribution.items():
        print(f"{label:<8}{count:>3}")


# ---------------------------------------------------------------------------
# JSON output
# ---------------------------------------------------------------------------

def save_summary(
    summary: dict[str, Any],
    output_directory: str | Path,
) -> Path:
    """Write summary.json into the existing run output directory."""
    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)

    summary_path = output_directory / "summary.json"

    with summary_path.open("w", encoding="utf-8") as file:
        json.dump(
            summary,
            file,
            indent=2,
            sort_keys=True,
        )
        file.write("\n")

    return summary_path