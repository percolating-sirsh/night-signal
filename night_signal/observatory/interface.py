"""Synthetic observatory contract. build() -> Observatory; no IO or hidden clock.

Snapshot values depend only on the explicit elapsed time and receiver settings.
"""
from dataclasses import dataclass
from typing import Literal, Protocol

@dataclass(frozen=True)
class Target:
    id: str
    name: str
    designation: str
    ra: str
    dec: str
    x: float
    y: float
    kind: str
    distance: str
    description: str
    frequency: float

@dataclass(frozen=True)
class SignalEvent:
    id: str
    time: float
    level: Literal["info", "watch", "signal"]
    title: str
    detail: str

@dataclass(frozen=True)
class Snapshot:
    """Confidence is a percentage0–100; trace samples alone are normalized0–1."""
    elapsed: float
    target_id: str
    frequency: float
    gain: float
    snr: float
    flux: float
    drift: float
    confidence: float
    spectrum: tuple[float, ...]
    waveform: tuple[float, ...]
    events: tuple[SignalEvent, ...]

class Observatory(Protocol):
    """Reject unknown targets and nonfinite/out-of-range inputs with ValueError."""
    def targets(self) -> tuple[Target, ...]: ...
    def snapshot(self, elapsed: float, target_id: str, frequency: float, gain: float) -> Snapshot: ...
