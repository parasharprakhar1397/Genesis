from __future__ import annotations

import math
import random

from .config import Config
from .geometry import Vector2, toroidal_distance, wrap_position
from .models import Food


class World:
    def __init__(self, config: Config, rng: random.Random) -> None:
        self.config = config
        self.rng = rng
        self.foods: list[Food] = []
        self._next_food_id = 0
        self._fill_food_sources()

    def random_position(self) -> Vector2:
        return Vector2(
            self.rng.uniform(0.0, self.config.world_width),
            self.rng.uniform(0.0, self.config.world_height),
        )

    def _spawn_food(self) -> Food:
        food = Food(
            food_id=self._next_food_id,
            position=self.random_position(),
            energy=self.config.category_energy[(category := self.rng.choices(self.config.CATEGORIES, weights=[self.config.category_probabilities[c] for c in self.config.CATEGORIES])[0])],
            category=category,
        )
        self._next_food_id += 1
        return food

    def _fill_food_sources(self) -> None:
        while len(self.foods) < self.config.food_count:
            self.foods.append(self._spawn_food())

    def spawn_replacement_food(self) -> None:
        self.foods.append(self._spawn_food())

    def signal_at(self, position: Vector2, sensory_range: float) -> float:
        signal = 0.0
        for food in self.foods:
            distance = toroidal_distance(
                position,
                food.position,
                self.config.world_width,
                self.config.world_height,
            )
            if distance <= sensory_range:
                signal += max(0.0, 1.0 - distance / sensory_range)
        return signal

    def consume_food(self, organism_position: Vector2) -> tuple[float, list[Food]]:
        candidates = [
            food
            for food in self.foods
            if toroidal_distance(
                organism_position,
                food.position,
                self.config.world_width,
                self.config.world_height,
            )
            <= self.config.consumption_radius
        ]
        if not candidates:
            return 0.0, []

        # The caller resolves competition across organisms. This method is only
        # responsible for identifying food at one organism's position.
        return sum(food.energy for food in candidates), candidates

    def remove_food(self, food: Food) -> None:
        self.foods.remove(food)
        self.spawn_replacement_food()

    def wrap(self, position: Vector2) -> Vector2:
        return wrap_position(
            position,
            self.config.world_width,
            self.config.world_height,
        )
