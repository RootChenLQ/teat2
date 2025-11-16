"""Time marching utilities for the hydrodynamic model."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, Iterable, List, Mapping, MutableMapping, Sequence

from .model import ModelState, TwoGateThreeChannelModel

GatePolicy = Callable[[float], float]
BoundaryOverridePolicy = Callable[[float], Mapping[str, float]]


@dataclass(slots=True)
class SimulationConfig:
    duration: float
    time_step: float

    def steps(self) -> int:
        if self.time_step <= 0:
            raise ValueError("time_step must be positive")
        return int(self.duration / self.time_step)


class HydrodynamicSimulator:
    """Driver that advances the model using configurable policies."""

    def __init__(
        self,
        model: TwoGateThreeChannelModel,
        config: SimulationConfig,
        *,
        gate_policies: Mapping[str, GatePolicy] | None = None,
        boundary_overrides: BoundaryOverridePolicy | None = None,
    ) -> None:
        self.model = model
        self.config = config
        self.gate_policies = dict(gate_policies) if gate_policies else {}
        self.boundary_overrides = boundary_overrides

    def _evaluate_gate_fractions(self, time_seconds: float) -> Dict[str, float]:
        fractions: Dict[str, float] = {}
        for name, policy in self.gate_policies.items():
            fractions[name] = max(0.0, min(1.0, float(policy(time_seconds))))
        return fractions

    def run(self) -> List[ModelState]:
        states: List[ModelState] = [self.model.state]
        dt = self.config.time_step
        total_steps = self.config.steps()
        for step_idx in range(total_steps):
            current_time = self.model.state.time
            gate_fraction = self._evaluate_gate_fractions(current_time)
            overrides = self.boundary_overrides(current_time) if self.boundary_overrides else None
            new_state = self.model.step(
                dt,
                gate_opening_fraction=gate_fraction if gate_fraction else None,
                boundary_overrides=overrides,
            )
            states.append(new_state)
        return states
