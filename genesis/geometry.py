from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class Vector2:
    x: float
    y: float


def wrap_position(position: Vector2, width: float, height: float) -> Vector2:
    return Vector2(position.x % width, position.y % height)


def toroidal_delta(a: Vector2, b: Vector2, width: float, height: float) -> Vector2:
    dx = b.x - a.x
    dy = b.y - a.y

    if dx > width / 2:
        dx -= width
    elif dx < -width / 2:
        dx += width

    if dy > height / 2:
        dy -= height
    elif dy < -height / 2:
        dy += height

    return Vector2(dx, dy)


def toroidal_distance(a: Vector2, b: Vector2, width: float, height: float) -> float:
    delta = toroidal_delta(a, b, width, height)
    return math.hypot(delta.x, delta.y)


def sensor_position(
    position: Vector2,
    heading: float,
    relative_angle: float,
    offset: float,
    width: float,
    height: float,
) -> Vector2:
    return wrap_position(
        Vector2(
            position.x + offset * math.cos(heading + relative_angle),
            position.y + offset * math.sin(heading + relative_angle),
        ),
        width,
        height,
    )
