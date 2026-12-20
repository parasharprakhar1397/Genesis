from __future__ import annotations

import math

from .config import Config
from .geometry import Vector2
from .models import Organism
from .world import World


def move(organism: Organism, steering_delta: float, world: World, config: Config) -> None:
    organism.heading += steering_delta
    organism.position = world.wrap(
        Vector2(
            organism.position.x + organism.traits.movement_speed * math.cos(organism.heading),
            organism.position.y + organism.traits.movement_speed * math.sin(organism.heading),
        )
    )


def apply_energy_cost(organism: Organism, config: Config) -> float:
    cost = config.base_metabolic_cost + organism.traits.movement_energy_cost
    organism.energy -= cost
    organism.total_energy_spent += cost
    return cost
