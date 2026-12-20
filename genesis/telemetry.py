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
        self.encounter_events: list[dict] = []
        self.metrics: list[dict] = []

    def record_metrics(self, tick, organisms, passes, consumed, deaths) -> None:
        alive = [o for o in organisms if o.alive]
        row = {"tick": tick, "living_count": len(alive), "deaths": deaths}
        for category in ("NORMAL", "POISON", "PREMIUM"):
            row[f"{category.lower()}_portions_consumed"] = consumed[category]
            row[f"{category.lower()}_pass_decisions"] = passes[category]
            row[f"{category.lower()}_mean_learned_value"] = sum(o.learned_values[category] for o in alive) / len(alive) if alive else ""
        self.metrics.append(row)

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
            fields += [f"learned_{c.lower()}" for c in ("NORMAL", "POISON", "PREMIUM")]
            fields += [f"{c.lower()}_consequence_total" for c in ("NORMAL", "POISON", "PREMIUM")]
            fields += ["total_negative_food_consequence"]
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
                    **{f"learned_{c.lower()}": organism.learned_values[c] for c in ("NORMAL", "POISON", "PREMIUM")},
                    **{f"{c.lower()}_consequence_total": organism.category_intake[c] for c in ("NORMAL", "POISON", "PREMIUM")},
                    "total_negative_food_consequence": organism.total_negative_food_consequence,
                })

        for filename, rows, fallback in (("encounters.csv", self.encounter_events, ["tick", "organism_id", "food_id", "category", "distance", "decision", "p_consume", "v_before", "delta_e_received", "v_after", "organism_energy_after"]), ("metrics.csv", self.metrics, ["tick", "living_count", "deaths"])):
            with (output_dir / filename).open("w", newline="", encoding="utf-8") as f:
                fields = list(rows[0]) if rows else fallback
                writer = csv.DictWriter(f, fieldnames=fields); writer.writeheader(); writer.writerows(rows)

        with (output_dir / "config.json").open("w", encoding="utf-8") as f:
            json.dump({**config.as_dict(), "actual_seed": seed, "completed_ticks": completed_ticks}, f, indent=2)
