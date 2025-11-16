"""Boundary condition abstractions for the hydrodynamic model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Protocol, Union

BoundaryValue = Union[float, Callable[[float], float]]


class SupportsTimeSeries(Protocol):
    """Protocol for objects that can return a value at a given time."""

    def __call__(self, time_seconds: float) -> float:  # pragma: no cover - structural typing
        ...


@dataclass(slots=True)
class BoundaryCondition:
    """Represents a boundary condition for water level or discharge."""

    name: str
    kind: str
    value: BoundaryValue
    description: str = ""

    def evaluate(self, time_seconds: float) -> float:
        """Return the boundary value at the given simulation time."""

        if callable(self.value):
            return float(self.value(time_seconds))
        return float(self.value)

    @property
    def is_level(self) -> bool:
        return self.kind.lower() == "level"

    @property
    def is_discharge(self) -> bool:
        return self.kind.lower() == "discharge"
