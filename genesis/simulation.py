from __future__ import annotations

import math
import random

from .config import Config
from .controller import steer
from .geometry import Vector2, toroidal_distance
from .models import Organism, Traits
from .perception import Observation, sense
from .physics import apply_energy_cost, move
from .telemetry import Telemetry
from .world import World


class Simulation:
    def __init__(self, config: Config | None = None) -> None:
        self.config = config or Config()
        self.rng = random.Random(self.config.random_seed)
        self.world = World(self.config, self.rng)
        self.organisms = self._create_population()
        self.telemetry = Telemetry()
        self.tick = 0

    def _create_population(self) -> list[Organism]:
        organisms: list[Organism] = []
        for organism_id in range(self.config.population_size):
            traits = Traits(
                movement_speed=self.rng.uniform(self.config.min_speed, self.config.max_speed),
                movement_energy_cost=self.rng.uniform(
                    self.config.min_movement_cost,
                    self.config.max_movement_cost,
                ),
                sensory_range=self.rng.uniform(
                    self.config.min_sensory_range,
                    self.config.max_sensory_range,
                ),
            )
            organisms.append(
                Organism(
                    organism_id=organism_id,
                    position=Vector2(
                        self.rng.uniform(0.0, self.config.world_width),
                        self.rng.uniform(0.0, self.config.world_height),
                    ),
                    heading=self.rng.uniform(-math.pi, math.pi),
                    energy=self.config.starting_energy,
                    traits=traits,
                )
            )
        return organisms

    def _sense_all(self) -> dict[int, Observation]:
        return {
            organism.organism_id: sense(organism, self.world, self.config)
            for organism in self.organisms
            if organism.alive
        }

    def _decide_all(self, observations: dict[int, Observation]) -> dict[int, float]:
        return {
            organism_id: steer(observation, self.config)
            for organism_id, observation in observations.items()
        }

    def _move_all(self, actions: dict[int, float]) -> None:
        for organism in self.organisms:
            if organism.alive:
                move(organism, actions[organism.organism_id], self.world, self.config)

    def _apply_metabolism(self) -> None:
        for organism in self.organisms:
            if organism.alive:
                apply_energy_cost(organism, self.config)

    def _resolve_food(self) -> None:
        # Resolve all contenders from the same post-movement world state,
        # independently of organism iteration order.
        contenders: dict[int, list[tuple[Organism, float]]] = {}
        for organism in self.organisms:
            if not organism.alive or organism.energy < 0:
                continue
            for food in self.world.foods:
                distance = toroidal_distance(
                    organism.position,
                    food.position,
                    self.config.world_width,
                    self.config.world_height,
                )
                if distance <= self.config.consumption_radius:
                    contenders.setdefault(food.food_id, []).append((organism, distance))

        food_by_id = {food.food_id: food for food in self.world.foods}
        consumed_food_ids: set[int] = set()
        tie_tolerance = 1e-12

        for food_id, candidates in contenders.items():
            food = food_by_id[food_id]
            candidates.sort(key=lambda item: item[1])
            closest_distance = candidates[0][1]
            tied = [
                organism
                for organism, distance in candidates
                if abs(distance - closest_distance) <= tie_tolerance
            ]
            share = food.energy / len(tied)
            for organism in tied:
                organism.energy += share
                organism.food_consumed_count += 1
                organism.total_energy_gained += share
            consumed_food_ids.add(food_id)

        if consumed_food_ids:
            self.world.foods = [
                food for food in self.world.foods if food.food_id not in consumed_food_ids
            ]
            for _ in consumed_food_ids:
                self.world.spawn_replacement_food()

    def _apply_death(self) -> None:
        for organism in self.organisms:
            if organism.alive and organism.energy <= 0:
                organism.alive = False
                organism.death_tick = self.tick + 1

    def step(self) -> None:
        if self.tick >= self.config.max_ticks:
            return
        if not any(organism.alive for organism in self.organisms):
            return

        observations = self._sense_all()
        actions = self._decide_all(observations)
        self._move_all(actions)
        self._apply_metabolism()
        self._resolve_food()
        self._apply_death()

        for organism in self.organisms:
            if organism.organism_id in observations:
                self.telemetry.record(
                    tick=self.tick + 1,
                    organism=organism,
                    observation=observations[organism.organism_id],
                    steering_delta=actions[organism.organism_id],
                )

        self.tick += 1

    def run(self) -> None:
        while self.tick < self.config.max_ticks and any(o.alive for o in self.organisms):
            self.step()

    @property
    def alive_count(self) -> int:
        return sum(organism.alive for organism in self.organisms)
