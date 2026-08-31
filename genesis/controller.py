from __future__ import annotations

from .config import Config
from .perception import Observation


def clamp(value: float, lower: float, upper: float) -> float:
    return max(lower, min(upper, value))


def steer(observation: Observation, config: Config) -> float:
    delta = config.steering_gain * (
        observation.left_signal - observation.right_signal
    )
    return clamp(delta, -config.max_turn_rate, config.max_turn_rate)
