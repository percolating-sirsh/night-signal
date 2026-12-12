"""Bounded repeatable signal synthesis for a fictional observatory."""
import math
from night_signal.observatory.interface import SignalEvent, Snapshot, Target


def bounded(value: float) -> float:
    return round(max(0.0, min(1.0, value)), 5)


def texture(index: int, elapsed: float, seed: float) -> float:
    """A smooth deterministic noise floor, independent of process random state."""
    return (math.sin(index * 7.13 + elapsed * 1.9 + seed)
            + math.sin(index * 2.71 - elapsed * .7 + seed * .3)) * .025


def traces(elapsed: float, seed: float, response: float, gain: float,
           phase: float) -> tuple[tuple[float, ...], tuple[float, ...]]:
    centre = 31.5 + math.sin(elapsed / 13 + seed) * 2.0
    width = 1.8 + math.sin(seed) ** 2 * 2.2
    strength = response * (.35 + .6 * gain / 100) * (.7 + .3 * phase)
    spectrum = tuple(bounded(.075 + texture(i, elapsed, seed)
                     + strength * math.exp(-((i - centre) / width) ** 2)
                     + .14 * strength * math.exp(-((i - centre - 12) / 2) ** 2))
                     for i in range(64))
    waveform = tuple(bounded(.5 + texture(i, elapsed, seed)
                     + strength * .37 * math.sin(i * .36 - elapsed * 3)
                     * (.65 + .35 * math.cos(i * .061 + elapsed))) for i in range(128))
    return spectrum, waveform


def events(elapsed: float, target: Target, response: float) -> tuple[SignalEvent, ...]:
    items = [SignalEvent(target.id + "-lock", 0, "info", "Receiver aligned",
                         "Synthetic field loaded. Tune to %.2f MHz." % target.frequency)]
    if elapsed >= 8:
        items.append(SignalEvent(target.id + "-baseline", 8, "info", "Baseline established",
                                 "The first eight seconds define the local noise floor."))
    if elapsed >= 18 and response > .35:
        items.append(SignalEvent(target.id + "-candidate", 18, "watch", "Narrow-band candidate",
                                 "Coherent structure detected above the simulated background."))
    if elapsed >= 35 and response > .65:
        items.append(SignalEvent(target.id + "-repeat", 35, "signal", "Repeating signature",
                                 "The candidate repeats. Capture an investigation to preserve this receiver setting."))
    return tuple(reversed(items))


def synthesize(elapsed: float, target: Target, frequency: float, gain: float) -> Snapshot:
    seed = sum(ord(char) for char in target.id) * .13
    drift = math.sin(elapsed / 17 + seed) * .022
    response = math.exp(-((frequency - target.frequency - drift) / .18) ** 2)
    phase = (1 + math.sin(elapsed * .28 + seed)) / 2
    spectrum, waveform = traces(elapsed, seed, response, gain, phase)
    amplitude = .2 if target.id == "mira" else 1
    snr = round(1.2 + response * gain * .37 * amplitude * (.8 + .2 * phase), 2)
    return Snapshot(elapsed, target.id, frequency, gain, snr,
                    round(.12 + response * gain * .021 * amplitude, 3),
                    round(drift * 1000, 2), round(min(99.0, 21.0 + snr / 38 * 100), 2),
                    spectrum, waveform, events(elapsed, target, response))
