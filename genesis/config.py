from dataclasses import dataclass


@dataclass(frozen=True)
class Config:
    world_width: float = 100.0
    world_height: float = 100.0

    population_size: int = 100
    starting_energy: float = 100.0

    food_count: int = 25
    food_energy: float = 60.0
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

    def as_dict(self) -> dict:
        return {
            "world_width": self.world_width,
            "world_height": self.world_height,
            "population_size": self.population_size,
            "starting_energy": self.starting_energy,
            "food_count": self.food_count,
            "food_energy": self.food_energy,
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
