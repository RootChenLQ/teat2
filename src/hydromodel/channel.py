"""Channel hydraulics utilities."""

from __future__ import annotations

from dataclasses import dataclass

from .gate import GRAVITY


@dataclass(slots=True)
class Channel:
    """Rectangular channel using Manning's formula."""

    name: str
    length: float
    bottom_width: float
    mannings_n: float
    invert_upstream: float
    invert_downstream: float

    def _depth_from_head(self, head: float, invert: float) -> float:
        return max(head - invert, 0.0)

    def _area(self, depth: float) -> float:
        return depth * self.bottom_width

    def _wetted_perimeter(self, depth: float) -> float:
        if depth <= 0.0:
            return self.bottom_width
        return self.bottom_width + 2.0 * depth

    def discharge(self, head_upstream: float, head_downstream: float) -> float:
        """Discharge from upstream to downstream (positive when head_up > head_down)."""

        depth_up = self._depth_from_head(head_upstream, self.invert_upstream)
        depth_down = self._depth_from_head(head_downstream, self.invert_downstream)
        avg_depth = (depth_up + depth_down) * 0.5
        if avg_depth <= 0.0 or self.length <= 0.0:
            return 0.0
        area = self._area(avg_depth)
        perimeter = self._wetted_perimeter(avg_depth)
        hydraulic_radius = area / max(perimeter, 1e-6)
        slope = (head_upstream - head_downstream) / self.length
        if abs(slope) < 1e-6:
            return 0.0
        discharge_mag = (area * hydraulic_radius ** (2.0 / 3.0) / self.mannings_n) * abs(slope) ** 0.5
        return discharge_mag if slope > 0 else -discharge_mag

    def conveyance(self, head_upstream: float, head_downstream: float) -> float:
        """Return absolute conveyance capacity in m^3/s for diagnostics."""

        return abs(self.discharge(head_upstream, head_downstream))
