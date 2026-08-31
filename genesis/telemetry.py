from __future__ import annotations

import csv
import json
from pathlib import Path

from .config import Config
from .models import Organism
from .perception import Observation


class Telemetry:
    def __init__(self) -> None:
        self.rows: list[dict] = []

    def record(
        self,
        tick: int,
        organism: Organism,
        observation: Observation,
        steering_delta: float,
    ) -> None:
        self.rows.append(
            {
                "tick": tick,
                "organism_id": organism.organism_id,
                "x": organism.position.x,
                "y": organism.position.y,
                "energy": organism.energy,
                "s_l": observation.left_signal,
                "s_r": observation.right_signal,
                "steering_delta": steering_delta,
                "alive": organism.alive,
            }
        )

    def write(
        self,
        output_dir: Path,
        organisms: list[Organism],
        config: Config,
        seed: int,
        completed_ticks: int,
    ) -> None:
        output_dir.mkdir(parents=True, exist_ok=True)

        with (output_dir / "timeseries.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(self.rows[0].keys()) if self.rows else [
                "tick", "organism_id", "x", "y", "energy", "s_l", "s_r", "steering_delta", "alive"
            ])
            writer.writeheader()
            writer.writerows(self.rows)

        with (output_dir / "organisms.csv").open("w", newline="", encoding="utf-8") as f:
            fields = [
                "organism_id", "initial_x", "initial_y", "initial_heading",
                "movement_speed", "movement_energy_cost", "sensory_range",
                "death_tick", "final_energy", "food_consumed_count",
                "total_energy_gained", "total_energy_spent",
            ]
            writer = csv.DictWriter(f, fieldnames=fields)
            writer.writeheader()
            for organism in organisms:
                writer.writerow({
                    "organism_id": organism.organism_id,
                    "initial_x": organism.initial_position.x,
                    "initial_y": organism.initial_position.y,
                    "initial_heading": organism.initial_heading,
                    "movement_speed": organism.traits.movement_speed,
                    "movement_energy_cost": organism.traits.movement_energy_cost,
                    "sensory_range": organism.traits.sensory_range,
                    "death_tick": organism.death_tick,
                    "final_energy": organism.energy,
                    "food_consumed_count": organism.food_consumed_count,
                    "total_energy_gained": organism.total_energy_gained,
                    "total_energy_spent": organism.total_energy_spent,
                })

        with (output_dir / "config.json").open("w", encoding="utf-8") as f:
            json.dump({**config.as_dict(), "actual_seed": seed, "completed_ticks": completed_ticks}, f, indent=2)
