import math
import pytest
from tests.util import real
from fakes.observatory import build as fake_observatory


def test_repeatable_snapshot() -> None:
    """OBS-1: Explicit inputs reproduce telemetry and normalized traces."""
    source = real("observatory")()
    frame = source.snapshot(20, "vela", 1420.4, 65)
    assert frame == source.snapshot(20, "vela", 1420.4, 65)
    assert 50 < frame.confidence <= 100
    assert 50 < fake_observatory().snapshot(20, "vela", 1420.4, 65).confidence <= 100
    assert len(frame.spectrum) == 64 and len(frame.waveform) == 128
    assert all(math.isfinite(v) and 0 <= v <= 1 for v in frame.spectrum + frame.waveform)
    assert {"vela", "cygnus", "lyra", "orion", "cassiopeia", "perseus"} <= {t.id for t in source.targets()}


def test_receiver_changes_and_validation() -> None:
    """OBS-2: Receiver tuning changes signal and invalid input is refused."""
    source = real("observatory")()
    assert source.snapshot(20, "vela", 1420.4, 65) != source.snapshot(20, "vela", 1430, 30)
    for args in [(20, "missing", 1420.4, 65), (float("nan"), "vela", 1420.4, 65), (20, "vela", 0, 65)]:
        with pytest.raises(ValueError):
            source.snapshot(*args)
