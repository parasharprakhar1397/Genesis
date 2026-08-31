from __future__ import annotations

from dataclasses import dataclass

from .config import Config
from .geometry import sensor_position
from .models import Organism
from .world import World


@dataclass(frozen=True)
class Observation:
    left_signal: float
    right_signal: float


def sense(organism: Organism, world: World, config: Config) -> Observation:
    left_position = sensor_position(
        organism.position,
        organism.heading,
        +config.sensor_angle,
        config.sensor_offset,
        config.world_width,
        config.world_height,
    )
    right_position = sensor_position(
        organism.position,
        organism.heading,
        -config.sensor_angle,
        config.sensor_offset,
        config.world_width,
        config.world_height,
    )

    return Observation(
        left_signal=world.signal_at(left_position, organism.traits.sensory_range),
        right_signal=world.signal_at(right_position, organism.traits.sensory_range),
    )
