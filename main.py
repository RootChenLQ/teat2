"""Example runner for the two-gate three-channel hydrodynamic model."""

from __future__ import annotations

from math import sin, tau
from typing import Dict

from hydromodel import (
    BoundaryCondition,
    Channel,
    Gate,
    HydrodynamicSimulator,
    Pool,
    SimulationConfig,
    TwoGateThreeChannelModel,
)


def sinusoidal_boundary(base: float, amplitude: float, period_hours: float):
    period_seconds = period_hours * 3600.0

    def _wave(time_seconds: float) -> float:
        return base + amplitude * sin(tau * time_seconds / period_seconds)

    return _wave


def constant(value: float):
    def _fn(_: float) -> float:
        return value

    return _fn


def build_model() -> TwoGateThreeChannelModel:
    pool = Pool(name="Central Basin", surface_area=8000.0, bottom_elevation=10.0, initial_level=12.0)
    inlet_gate = Gate(name="G1", width=5.0, discharge_coeff=0.62, max_opening=2.0, opening=1.0)
    outlet_gate = Gate(name="G2", width=4.0, discharge_coeff=0.60, max_opening=1.5, opening=0.8)
    lateral_channel = Channel(
        name="Bypass",
        length=120.0,
        bottom_width=6.0,
        mannings_n=0.025,
        invert_upstream=10.0,
        invert_downstream=10.2,
    )

    boundaries: Dict[str, BoundaryCondition] = {
        "upstream": BoundaryCondition(
            name="Upstream Stage",
            kind="level",
            value=sinusoidal_boundary(base=13.0, amplitude=0.3, period_hours=12.0),
            description="Tidal oscillation at intake",
        ),
        "lateral": BoundaryCondition(
            name="Lateral Stage",
            kind="level",
            value=constant(11.5),
            description="Industrial canal head",
        ),
        "downstream": BoundaryCondition(
            name="Downstream Stage",
            kind="level",
            value=constant(11.0),
            description="Tailwater condition",
        ),
    }

    return TwoGateThreeChannelModel(pool, inlet_gate, outlet_gate, lateral_channel, boundaries)


def main() -> None:
    model = build_model()

    gate_policies = {
        "G1": lambda t: 0.8 if t < 6 * 3600 else 0.5,
        "G2": lambda t: 0.6 if t < 9 * 3600 else 0.9,
    }

    config = SimulationConfig(duration=24 * 3600, time_step=600)
    simulator = HydrodynamicSimulator(model, config, gate_policies=gate_policies)
    states = simulator.run()

    print("time_h, pool_level_m, q_gate_in_m3s, q_gate_out_m3s, q_lateral_m3s")
    for state in states[1::6]:  # print every hour
        flows = state.flows
        print(
            f"{state.time/3600:5.1f}, {state.pool_level:6.3f}, "
            f"{flows.get('gate:G1', 0.0):8.2f}, {abs(flows.get('gate:G2', 0.0)):8.2f}, "
            f"{flows.get('channel:Bypass', 0.0):8.2f}"
        )


if __name__ == "__main__":
    main()
