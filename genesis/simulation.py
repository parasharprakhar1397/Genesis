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
    @staticmethod
    def consume_probability(value: float, v_thresh: float = -10.0, tau: float = 2.5) -> float:
        if value >= 0:
            return 1.0
        return 1.0 / (1.0 + math.exp(-(value - v_thresh) / tau))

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
        encounters = []
        passes = {c: 0 for c in self.config.CATEGORIES}
        consumed = {c: 0 for c in self.config.CATEGORIES}
        food_snapshot = sorted(list(self.world.foods), key=lambda f: f.food_id)
        organisms_snapshot = [o for o in self.organisms if o.alive and o.energy >= 0]
        consumed_food_ids: set[int] = set()
        tie_tolerance = 1e-12
        for food in food_snapshot:
            candidates = []
            for organism in organisms_snapshot:
                distance = toroidal_distance(organism.position, food.position, self.config.world_width, self.config.world_height)
                if distance <= self.config.consumption_radius:
                    candidates.append((distance, organism.organism_id, organism))
            candidates.sort(key=lambda x: (x[0], x[1]))
            i = 0
            while i < len(candidates):
                tier_dist = candidates[i][0]
                tier = []
                while i < len(candidates) and abs(candidates[i][0] - tier_dist) <= tie_tolerance:
                    tier.append(candidates[i]); i += 1
                decisions = []
                for distance, _, organism in tier:
                    value = organism.learned_values[food.category]
                    p = self.consume_probability(value, self.config.v_thresh, self.config.tau)
                    decision = "CONSUME" if p >= 1.0 or self.rng.random() < p else "PASS"
                    if decision == "PASS": passes[food.category] += 1
                    decisions.append((distance, organism, value, p, decision))
                consumers = [d for d in decisions if d[4] == "CONSUME"]
                if consumers:
                    share = self.config.category_energy[food.category] / len(consumers)
                    for distance, organism, value, p, decision in decisions:
                        delta = share if decision == "CONSUME" else 0.0
                        before = organism.learned_values[food.category]
                        organism.energy += delta
                        if decision == "CONSUME":
                            organism.food_consumed_count += 1
                        if delta != 0:
                            organism.category_intake[food.category] += delta
                            consumed[food.category] += 1
                            if delta > 0: organism.total_energy_gained += delta
                            else: organism.total_negative_food_consequence += delta
                            organism.learned_values[food.category] = before + self.config.alpha * (delta - before)
                        encounters.append(dict(tick=self.tick+1, organism_id=organism.organism_id, food_id=food.food_id, category=food.category, distance=distance, decision=decision, p_consume=p, v_before=value, delta_e_received=delta, v_after=organism.learned_values[food.category], organism_energy_after=organism.energy))
                    consumed_food_ids.add(food.food_id)
                    break
                for distance, organism, value, p, decision in decisions:
                    encounters.append(dict(tick=self.tick+1, organism_id=organism.organism_id, food_id=food.food_id, category=food.category, distance=distance, decision=decision, p_consume=p, v_before=value, delta_e_received=0.0, v_after=value, organism_energy_after=organism.energy))
        self.telemetry.encounter_events.extend(encounters)
        self._pending_metrics = (passes, consumed)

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
        passes, consumed = self._pending_metrics
        self.telemetry.record_metrics(self.tick+1, self.organisms, passes, consumed, sum(not o.alive and o.death_tick == self.tick+1 for o in self.organisms))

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
