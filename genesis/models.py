from __future__ import annotations

from dataclasses import dataclass, field

from .geometry import Vector2


@dataclass(frozen=True)
class Traits:
    movement_speed: float
    movement_energy_cost: float
    sensory_range: float


@dataclass
class Food:
    food_id: int
    position: Vector2
    energy: float
    category: str = "NORMAL"


@dataclass
class Organism:
    organism_id: int
    position: Vector2
    heading: float
    energy: float
    traits: Traits
    alive: bool = True
    death_tick: int | None = None
    food_consumed_count: int = 0
    total_energy_gained: float = 0.0
    total_energy_spent: float = 0.0
    learned_values: dict[str, float] = field(default_factory=lambda: {k: 0.0 for k in ("NORMAL", "POISON", "PREMIUM")})
    category_intake: dict[str, float] = field(default_factory=lambda: {k: 0.0 for k in ("NORMAL", "POISON", "PREMIUM")})
    total_negative_food_consequence: float = 0.0
    initial_position: Vector2 = field(init=False)
    initial_heading: float = field(init=False)

    def __post_init__(self) -> None:
        self.initial_position = self.position
        self.initial_heading = self.heading
