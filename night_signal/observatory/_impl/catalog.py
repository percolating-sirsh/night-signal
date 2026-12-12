"""Fictional training targets, positioned on a normalized observation plate."""
from night_signal.observatory.interface import Target


def catalog() -> tuple[Target, ...]:
    """Return fresh records so a caller cannot mutate the next observation."""
    return (
        _target("vela", "Vela Echo", "NS-084", "08h 35m", "−45° 10′", .61, .45,
                "Transient", "815 ly", 1420.4,
                "A narrow-band echo emerges from the Vela field. Follow its repeating pulse and distinguish it from receiver noise."),
        _target("cygnus", "Cygnus Drift", "NS-197", "20h 32m", "+40° 57′", .26, .30,
                "Drifting source", "4,600 ly", 1420.65,
                "A slow frequency wander crosses the Cygnus field. Retune the receiver to recover the strongest trace."),
        _target("kepler", "Kepler Relay", "NS-442", "19h 01m", "+44° 16′", .78, .24,
                "Repeating pulse", "1,206 ly", 1420.2,
                "A compact sequence of evenly spaced pulses. Record a baseline before comparing its changing envelope."),
        _target("orion", "Orion Veil", "NS-042", "05h 35m", "−05° 23′", .38, .68,
                "Diffuse field", "1,344 ly", 1420.55,
                "A broad, low-contrast spectral feature is embedded in the Orion training field. Higher gain reveals the texture."),
        _target("lyra", "Lyra Pulse", "NS-173", "18h 36m", "+38° 47′", .49, .20,
                "Pulsar candidate", "960 ly", 1420.8,
                "A rapidly repeating candidate with a stable central frequency. Watch the pulse train against the noise floor."),
        _target("cassiopeia", "Cassiopeia Thread", "NS-011", "00h 52m", "+56° 37′", .17, .57,
                "Filament", "11,000 ly", 1420.35,
                "A faint thread of emission divides into neighbouring bands. Compare the centre and shoulders of its spectrum."),
        _target("atlas", "Atlas Beacon", "NS-227", "03h 47m", "+24° 06′", .82, .65,
                "Calibration source", "431 ly", 1420.45,
                "A steady synthetic beacon used to establish the instrument response. Tune precisely to maximise signal-to-noise."),
        _target("perseus", "Perseus Arc", "NS-033", "03h 19m", "+41° 30′", .33, .44,
                "Echo pair", "240 million ly", 1420.7,
                "Two synthetic echoes overlap at the edge of the Perseus field. Their interference produces a slowly breathing envelope."),
        _target("mira", "Mira Quiet", "NS-006", "02h 19m", "−02° 58′", .58, .82,
                "Quiet field", "299 ly", 1420.1,
                "A quiet comparison field with occasional low-level structure. Use it to distinguish a weak source from interference."),
    )


def _target(ident: str, name: str, designation: str, ra: str, dec: str, x: float,
            y: float, kind: str, distance: str, frequency: float, description: str) -> Target:
    return Target(id=ident, name=name, designation=designation, ra=ra, dec=dec,
                  x=x, y=y, kind=kind, distance=distance, frequency=frequency,
                  description=description)
