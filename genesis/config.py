from dataclasses import dataclass
import math


@dataclass(frozen=True)
class Config:
    world_width: float = 100.0
    world_height: float = 100.0

    population_size: int = 100
    starting_energy: float = 100.0

    food_count: int = 25
    food_energy: float = 60.0
    category_energy: dict[str, float] | None = None
    category_probabilities: dict[str, float] | None = None
    alpha: float = 0.3
    v_thresh: float = -10.0
    tau: float = 2.5
    consumption_radius: float = 1.0

    base_metabolic_cost: float = 0.5

    min_speed: float = 0.5
    max_speed: float = 2.5
    min_movement_cost: float = 0.2
    max_movement_cost: float = 1.2
    min_sensory_range: float = 8.0
    max_sensory_range: float = 32.0

    sensor_offset: float = 1.0
    sensor_angle: float = 3.141592653589793 / 4.0
    steering_gain: float = 0.8
    max_turn_rate: float = 3.141592653589793 / 4.0

    max_ticks: int = 1500
    random_seed: int = 42

    CATEGORIES = ("NORMAL", "POISON", "PREMIUM")

    def __post_init__(self) -> None:
        energies = self.category_energy or {"NORMAL": 10.0, "POISON": -20.0, "PREMIUM": 40.0}
        probabilities = self.category_probabilities or {"NORMAL": 0.40, "POISON": 0.30, "PREMIUM": 0.30}
        if set(energies) != set(self.CATEGORIES) or set(probabilities) != set(self.CATEGORIES):
            raise ValueError("category settings must define NORMAL, POISON, and PREMIUM")
        if any(p < 0 for p in probabilities.values()) or not math.isclose(sum(probabilities.values()), 1.0, abs_tol=1e-9):
            raise ValueError("category probabilities must be nonnegative and sum to 1")
        if not 0 <= self.alpha <= 1:
            raise ValueError("alpha must be in [0, 1]")
        if self.tau <= 0:
            raise ValueError("tau must be positive")
        object.__setattr__(self, "category_energy", dict(energies))
        object.__setattr__(self, "category_probabilities", dict(probabilities))

    def as_dict(self) -> dict:
        return {
            "world_width": self.world_width,
            "world_height": self.world_height,
            "population_size": self.population_size,
            "starting_energy": self.starting_energy,
            "food_count": self.food_count,
            "food_energy": self.food_energy,
            "category_energy": self.category_energy,
            "category_probabilities": self.category_probabilities,
            "alpha": self.alpha, "v_thresh": self.v_thresh, "tau": self.tau,
            "consumption_radius": self.consumption_radius,
            "base_metabolic_cost": self.base_metabolic_cost,
            "min_speed": self.min_speed,
            "max_speed": self.max_speed,
            "min_movement_cost": self.min_movement_cost,
            "max_movement_cost": self.max_movement_cost,
            "min_sensory_range": self.min_sensory_range,
            "max_sensory_range": self.max_sensory_range,
            "sensor_offset": self.sensor_offset,
            "sensor_angle": self.sensor_angle,
            "steering_gain": self.steering_gain,
            "max_turn_rate": self.max_turn_rate,
            "max_ticks": self.max_ticks,
            "random_seed": self.random_seed,
        }
