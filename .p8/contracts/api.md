# HTTP contract

The local server binds 127.0.0.1 by default and serves the console at /. JSON bodies use UTF-8. Errors are {"error":"human-readable detail"}, 400 for invalid input, 404 for missing records/assets. No API route writes without a deliberate POST or PATCH. JSON mutations require application/json and reject foreign Origin headers.

GET /api/targets → {"targets":[Target]}.
GET /api/snapshot?elapsed=0&target=vela&frequency=1420.4&gain=65 → Snapshot.
GET /api/investigations → {"investigations":[Investigation]}.
POST /api/investigations with InvestigationDraft → Investigation (201).
PATCH /api/investigations/<id> with {"notes":"...","status":"open"|"resolved"} → Investigation.
GET /api/health → {"status":"ok","simulation":true}.

Dataclass field names in interface.py are exact JSON keys. Tuples serialize as arrays. Snapshot has spectrum of 64 values and waveform of 128 values, each normalized between 0 and 1; confidence is 0–100, snr in dB, flux in synthetic Jy, drift in Hz/s. Target coordinates x,y are normalized 0–1. Frequency is MHz within 1400–1440; gain is 0–100; elapsed is seconds >=0 and <=86400. Default target id is vela, frequency1420.4 and gain65. Vela is a fictional training source, not a claim about the real pulsar.

A session clock lives in the client. Pausing freezes elapsed; a snapshot is deterministic for the same input. Backend computes all telemetry; the browser never invents successful live API data. Recording snapshots is explicit. Draft title1–120 chars, target_id1–80 chars, notes <=4000 chars; observed_at>=0 finite, frequency1400–1440, snr finite. Update preserves observation metadata. Records are newest first.

Targets: vela (Vela Echo), cygnus (Cygnus Drift), kepler (Kepler Relay), orion (Orion Veil), lyra (Lyra Pulse), cassiopeia (Cassiopeia Thread), atlas (Atlas Beacon), perseus (Perseus Arc), mira (Mira Quiet). These published ids remain stable.
