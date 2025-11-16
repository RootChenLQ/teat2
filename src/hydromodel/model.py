"""Hydrodynamic model composition for two gates and three channels."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Mapping, MutableMapping, Optional

from .boundary import BoundaryCondition
from .channel import Channel
from .gate import Gate
from .pool import Pool


@dataclass(slots=True)
class ModelState:
    """Snapshot of the model at a given time."""

    time: float
    pool_level: float
    pool_storage: float
    flows: Dict[str, float]
    boundaries: Dict[str, float]
    gate_openings: Dict[str, float]


class TwoGateThreeChannelModel:
    """Concrete configuration for a two-gate three-channel pool."""

    def __init__(
        self,
        pool: Pool,
        inlet_gate: Gate,
        outlet_gate: Gate,
        lateral_channel: Channel,
        boundaries: Mapping[str, BoundaryCondition],
    ) -> None:
        self.pool = pool
        self.inlet_gate = inlet_gate
        self.outlet_gate = outlet_gate
        self.lateral_channel = lateral_channel
        self.boundaries: Dict[str, BoundaryCondition] = dict(boundaries)
        self.state = ModelState(
            time=0.0,
            pool_level=self.pool.level,
            pool_storage=self.pool.storage,
            flows={},
            boundaries={},
            gate_openings={
                self.inlet_gate.name: self.inlet_gate.opening,
                self.outlet_gate.name: self.outlet_gate.opening,
            },
        )

    def _evaluate_boundaries(self, time_seconds: float, overrides: Optional[Mapping[str, float]]) -> Dict[str, float]:
        values: Dict[str, float] = {}
        for name, bc in self.boundaries.items():
            values[name] = bc.evaluate(time_seconds)
        if overrides:
            values.update({k: float(v) for k, v in overrides.items()})
        return values

    def step(
        self,
        dt: float,
        *,
        gate_opening_fraction: Optional[MutableMapping[str, float]] = None,
        boundary_overrides: Optional[Mapping[str, float]] = None,
    ) -> ModelState:
        """Advance the model by `dt` seconds."""

        if dt <= 0:
            raise ValueError("Time step must be positive")
        next_time = self.state.time + dt
        boundaries = self._evaluate_boundaries(next_time, boundary_overrides)

        if gate_opening_fraction:
            for gate in (self.inlet_gate, self.outlet_gate):
                if gate.name in gate_opening_fraction:
                    gate.set_opening(fraction=gate_opening_fraction[gate.name])

        upstream_head = boundaries.get("upstream", self.pool.level)
        downstream_head = boundaries.get("downstream", self.pool.level)
        lateral_head = boundaries.get("lateral", self.pool.level)

        q_inlet = self.inlet_gate.compute_flow(upstream_head, self.pool.level)
        q_outlet = self.outlet_gate.compute_flow(self.pool.level, downstream_head)
        q_lateral = self.lateral_channel.discharge(self.pool.level, lateral_head)

        net_inflow = q_inlet - q_outlet - q_lateral
        self.pool.apply_net_inflow(net_inflow, dt)

        flows = {
            f"gate:{self.inlet_gate.name}": q_inlet,
            f"gate:{self.outlet_gate.name}": -q_outlet,
            f"channel:{self.lateral_channel.name}": -q_lateral,
        }
        gate_openings = {
            self.inlet_gate.name: self.inlet_gate.opening,
            self.outlet_gate.name: self.outlet_gate.opening,
        }

        self.state = ModelState(
            time=next_time,
            pool_level=self.pool.level,
            pool_storage=self.pool.storage,
            flows=flows,
            boundaries=dict(boundaries),
            gate_openings=gate_openings,
        )
        return self.state

    def reset(self) -> None:
        """Reset to initial state."""

        self.pool.level = self.pool.initial_level
        self.state = ModelState(
            time=0.0,
            pool_level=self.pool.level,
            pool_storage=self.pool.storage,
            flows={},
            boundaries={},
            gate_openings={
                self.inlet_gate.name: self.inlet_gate.opening,
                self.outlet_gate.name: self.outlet_gate.opening,
            },
        )
