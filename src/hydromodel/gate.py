"""Gate abstractions for the hydrodynamic model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

GRAVITY = 9.80665  # m/s^2


@dataclass(slots=True)
class Gate:
    """Simple vertical gate description using orifice flow approximation."""

    name: str
    width: float
    discharge_coeff: float
    max_opening: float
    opening: float = 0.0
    min_opening: float = 0.0

    def set_opening(self, opening: Optional[float] = None, *, fraction: Optional[float] = None) -> None:
        """Update the gate opening either by absolute value or fraction of max."""

        if opening is None and fraction is None:
            raise ValueError("Either opening or fraction must be provided")
        if fraction is not None:
            opening = fraction * self.max_opening
        if opening is None:
            raise ValueError("Opening could not be resolved")
        opening = max(self.min_opening, min(opening, self.max_opening))
        self.opening = opening

    def compute_flow(self, upstream_head: float, downstream_head: float) -> float:
        """Return discharge through the gate using orifice equation."""

        head_diff = upstream_head - downstream_head
        if self.opening <= 0.0 or head_diff <= 0.0:
            return 0.0
        area = self.width * self.opening
        discharge = self.discharge_coeff * area * (2.0 * GRAVITY * head_diff) ** 0.5
        return discharge

    def __repr__(self) -> str:  # pragma: no cover - debug helper
        return (
            f"Gate(name={self.name!r}, width={self.width}, opening={self.opening}, "
            f"max_opening={self.max_opening})"
        )
