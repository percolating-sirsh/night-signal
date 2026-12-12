"""Deterministic contract fake for composition work."""
from night_signal.observatory.interface import Observatory, SignalEvent, Snapshot, Target

class FakeObservatory:
    def targets(self) -> tuple[Target, ...]:
        return (Target("vela", "Vela Echo", "NS-014", "08h 35m", "−45° 10′", .6, .4, "Pulsar", "Training sector", "Synthetic training source", 1420.4),)

    def snapshot(self, elapsed: float, target_id: str, frequency: float, gain: float) -> Snapshot:
        if target_id != "vela" or not 0 <= elapsed <= 86400 or not 1400 <= frequency <= 1440 or not 0 <= gain <= 100:
            raise ValueError("Invalid receiver settings")
        return Snapshot(elapsed, target_id, frequency, gain, 18.4, 2.3, .02, 91, (.2,) * 64, (.5,) * 128,
                        (SignalEvent("lock", 0, "info", "Receiver lock", "Synthetic training signal"),))

def build() -> Observatory:
    return FakeObservatory()
