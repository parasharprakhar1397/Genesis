from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

from genesis.analysis import (
    FOUND_FOOD_DIED,
    NEVER_FOUND_FOOD,
    SURVIVED,
    analyze_simulation,
    classify_organism,
    classify_population,
    food_distribution,
    organism_lifespan,
    save_summary,
)


def make_organism(
    organism_id: int,
    *,
    alive: bool,
    food_consumed_count: int,
    death_tick: int | None = None,
    movement_speed: float = 1.0,
    movement_energy_cost: float = 0.5,
    sensory_range: float = 10.0,
    total_energy_gained: float = 0.0,
    total_energy_spent: float = 100.0,
) -> SimpleNamespace:
    """Create a minimal organism-like object for analysis tests."""
    return SimpleNamespace(
        organism_id=organism_id,
        alive=alive,
        food_consumed_count=food_consumed_count,
        death_tick=death_tick,
        traits=SimpleNamespace(
            movement_speed=movement_speed,
            movement_energy_cost=movement_energy_cost,
            sensory_range=sensory_range,
        ),
        total_energy_gained=total_energy_gained,
        total_energy_spent=total_energy_spent,
    )


def make_simulation(
    organisms: list[SimpleNamespace],
    *,
    tick: int = 1500,
    seed: int = 42,
) -> SimpleNamespace:
    """Create a minimal simulation-like object for analysis tests."""
    return SimpleNamespace(
        organisms=organisms,
        tick=tick,
        config=SimpleNamespace(
            random_seed=seed,
        ),
    )


# ---------------------------------------------------------------------------
# Outcome classification
# ---------------------------------------------------------------------------


def test_outcome_groups_are_classified_correctly() -> None:
    never_found_food = make_organism(
        1,
        alive=False,
        food_consumed_count=0,
        death_tick=100,
    )

    found_food_died = make_organism(
        2,
        alive=False,
        food_consumed_count=3,
        death_tick=500,
    )

    survivor = make_organism(
        3,
        alive=True,
        food_consumed_count=4,
    )

    assert classify_organism(never_found_food) == NEVER_FOUND_FOOD
    assert classify_organism(found_food_died) == FOUND_FOOD_DIED
    assert classify_organism(survivor) == SURVIVED


def test_outcome_group_counts_sum_to_total() -> None:
    organisms = [
        make_organism(
            1,
            alive=False,
            food_consumed_count=0,
            death_tick=100,
        ),
        make_organism(
            2,
            alive=False,
            food_consumed_count=2,
            death_tick=300,
        ),
        make_organism(
            3,
            alive=True,
            food_consumed_count=5,
        ),
        make_organism(
            4,
            alive=False,
            food_consumed_count=0,
            death_tick=200,
        ),
        make_organism(
            5,
            alive=True,
            food_consumed_count=1,
        ),
    ]

    groups = classify_population(organisms)

    total = sum(len(group) for group in groups.values())

    assert total == len(organisms)
    assert len(groups[NEVER_FOUND_FOOD]) == 2
    assert len(groups[FOUND_FOOD_DIED]) == 1
    assert len(groups[SURVIVED]) == 2


# ---------------------------------------------------------------------------
# Lifespan
# ---------------------------------------------------------------------------


def test_dead_organism_lifespan_uses_death_tick() -> None:
    organism = make_organism(
        1,
        alive=False,
        food_consumed_count=0,
        death_tick=347,
    )

    assert organism_lifespan(organism, completed_ticks=1500) == 347.0


def test_survivor_lifespan_uses_completed_simulation_ticks() -> None:
    organism = make_organism(
        1,
        alive=True,
        food_consumed_count=3,
    )

    assert organism_lifespan(organism, completed_ticks=1500) == 1500.0


# ---------------------------------------------------------------------------
# Average calculations
# ---------------------------------------------------------------------------


def test_average_calculations_are_correct() -> None:
    organisms = [
        make_organism(
            1,
            alive=True,
            food_consumed_count=2,
            movement_speed=1.0,
            movement_energy_cost=0.4,
            sensory_range=10.0,
            total_energy_gained=120.0,
            total_energy_spent=80.0,
        ),
        make_organism(
            2,
            alive=False,
            food_consumed_count=4,
            death_tick=800,
            movement_speed=3.0,
            movement_energy_cost=0.8,
            sensory_range=30.0,
            total_energy_gained=240.0,
            total_energy_spent=160.0,
        ),
    ]

    simulation = make_simulation(organisms, tick=1500, seed=42)
    summary = analyze_simulation(simulation)

    assert summary["run"]["total_organisms"] == 2
    assert summary["run"]["survivors"] == 1
    assert summary["run"]["deaths"] == 1

    assert summary["lifespan"]["all_organisms"] == 1150.0
    assert summary["lifespan"]["survivors"] == 1500.0
    assert summary["lifespan"]["found_food_but_died"] == 800.0

    all_traits = summary["traits"]["all_organisms"]

    assert all_traits["movement_speed"] == 2.0
    assert abs(all_traits["movement_energy_cost"] - 0.6) < 1e-9
    assert all_traits["sensory_range"] == 20.0

    survivor_traits = summary["traits"]["survivors"]

    assert survivor_traits["movement_speed"] == 1.0
    assert survivor_traits["movement_energy_cost"] == 0.4
    assert survivor_traits["sensory_range"] == 10.0

    all_foraging = summary["foraging_energy"]["all_organisms"]

    assert all_foraging["food_eaten"] == 3.0
    assert all_foraging["energy_gained"] == 180.0
    assert all_foraging["energy_spent"] == 120.0


# ---------------------------------------------------------------------------
# Food distribution
# ---------------------------------------------------------------------------


def test_food_distribution_bins_are_correct() -> None:
    food_counts = [
        0,
        0,
        1,
        2,
        3,
        4,
        5,
        6,
        10,
        11,
        15,
        16,
        20,
        21,
        100,
    ]

    organisms = [
        make_organism(
            organism_id=index,
            alive=True,
            food_consumed_count=count,
        )
        for index, count in enumerate(food_counts)
    ]

    distribution = food_distribution(organisms)

    assert distribution == {
        "0": 2,
        "1": 1,
        "2": 1,
        "3": 1,
        "4-5": 2,
        "6-10": 2,
        "11-15": 2,
        "16-20": 2,
        "21+": 2,
    }

    assert sum(distribution.values()) == len(organisms)


# ---------------------------------------------------------------------------
# Empty groups
# ---------------------------------------------------------------------------


def test_empty_groups_do_not_crash() -> None:
    organisms = [
        make_organism(
            1,
            alive=True,
            food_consumed_count=3,
            movement_speed=2.0,
            movement_energy_cost=0.7,
            sensory_range=20.0,
        ),
    ]

    simulation = make_simulation(organisms, tick=1500)

    summary = analyze_simulation(simulation)

    assert summary["food_outcomes"]["never_found_food"] == 0
    assert summary["food_outcomes"]["found_food_but_died"] == 0
    assert summary["food_outcomes"]["survived"] == 1

    assert summary["lifespan"]["never_found_food"] == 0.0
    assert summary["lifespan"]["found_food_but_died"] == 0.0

    assert summary["traits"]["never_found_food"]["movement_speed"] == 0.0
    assert (
        summary["traits"]["found_food_but_died"]["movement_speed"]
        == 0.0
    )

    assert summary["foraging_energy"]["never_found_food"]["food_eaten"] == 0.0
    assert (
        summary["foraging_energy"]["found_food_but_died"]["food_eaten"]
        == 0.0
    )


def test_all_groups_empty_population_does_not_crash() -> None:
    simulation = make_simulation([], tick=1500)

    summary = analyze_simulation(simulation)

    assert summary["run"]["total_organisms"] == 0
    assert summary["run"]["survivors"] == 0
    assert summary["run"]["deaths"] == 0

    assert sum(summary["food_distribution"].values()) == 0


# ---------------------------------------------------------------------------
# JSON output
# ---------------------------------------------------------------------------


def test_summary_json_is_generated_correctly(tmp_path: Path) -> None:
    organisms = [
        make_organism(
            1,
            alive=True,
            food_consumed_count=2,
            movement_speed=1.5,
            movement_energy_cost=0.6,
            sensory_range=16.0,
            total_energy_gained=120.0,
            total_energy_spent=90.0,
        ),
        make_organism(
            2,
            alive=False,
            food_consumed_count=0,
            death_tick=400,
            movement_speed=1.0,
            movement_energy_cost=0.4,
            sensory_range=12.0,
            total_energy_gained=0.0,
            total_energy_spent=100.0,
        ),
    ]

    simulation = make_simulation(
        organisms,
        tick=1500,
        seed=42,
    )

    summary = analyze_simulation(simulation)
    summary_path = save_summary(summary, tmp_path)

    assert summary_path == tmp_path / "summary.json"
    assert summary_path.exists()

    with summary_path.open("r", encoding="utf-8") as file:
        loaded = json.load(file)

    assert loaded == summary
    assert loaded["run"]["seed"] == 42
    assert loaded["run"]["completed_ticks"] == 1500
    assert loaded["run"]["total_organisms"] == 2
    assert loaded["food_outcomes"]["survived"] == 1
    assert loaded["food_outcomes"]["never_found_food"] == 1