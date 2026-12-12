"""A deterministic synthetic receiver with no implicit clock or mutable state."""
import math
from night_signal.observatory.interface import Observatory, Snapshot, Target
from .catalog import catalog
from .synthesis import synthesize


class Receiver:
    def targets(self) -> tuple[Target, ...]:
        return catalog()

    def snapshot(self, elapsed: float, target_id: str, frequency: float, gain: float) -> Snapshot:
        _validate(elapsed, 0, 86400, "elapsed")
        _validate(frequency, 1400, 1440, "frequency")
        _validate(gain, 0, 100, "gain")
        target = next((item for item in self.targets() if item.id == target_id), None)
        if target is None:
            raise ValueError("Unknown target")
        return synthesize(float(elapsed), target, float(frequency), float(gain))


def _validate(value: float, low: float, high: float, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("%s must be a number" % name)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError("%s must be finite and between %s and %s" % (name, low, high))


def build() -> Observatory:
    return Receiver()
