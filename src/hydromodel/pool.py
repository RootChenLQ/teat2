"""Storage pool representation."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class Pool:
    """Simple prismatic storage pool."""

    name: str
    surface_area: float
    bottom_elevation: float
    initial_level: float
    level: float = field(init=False)

    def __post_init__(self) -> None:
        self.level = self.initial_level

    @property
    def storage(self) -> float:
        depth = max(self.level - self.bottom_elevation, 0.0)
        return depth * self.surface_area

    def apply_net_inflow(self, net_flow: float, dt: float) -> None:
        """Update pool level using continuity equation."""

        if self.surface_area <= 0.0:
            raise ValueError("Pool surface area must be positive")
        delta_volume = net_flow * dt
        new_storage = max(self.storage + delta_volume, 0.0)
        depth = new_storage / self.surface_area
        self.level = self.bottom_elevation + depth
