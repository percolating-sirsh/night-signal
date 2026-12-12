# Night Signal

Night Signal is a working fictional deep-space observatory: tune a receiver, navigate a celestial atlas, inspect synthetic signals, and preserve investigations in a durable archive. Its instrument-desk interface uses plotting paper, midnight blue, amber traces, and precise typography.

[Open the interactive preview](https://percolating-sirsh.github.io/night-signal/). The preview is explicitly a browser demo: investigations stay in local storage for that browser and site, do not sync across devices, and disappear if that site storage is cleared. The full application below uses a Python backend and SQLite persistence.

## Run the full observatory

Requires Python 3.10 or newer. The application itself uses only the standard library.

```sh
python3 -m night_signal.app --port 8752
```

Open http://127.0.0.1:8752. Choose a target, tune to its listed frequency, watch the candidate develop, and capture an investigation. Add notes and resolve it in the archive. Pause freezes observation time; tuning and target selection remain available. Opening the capture dialog freezes the selected target, observation time and receiver readings for that investigation, so live telemetry cannot change the record while you write.

Keyboard controls: **Space** pauses or resumes, **A** opens the archive, **R** records an investigation, and **?** opens help. Shortcuts stay inactive while typing or using a dialog.

Investigations live in `.data/night-signal.sqlite` and survive server restarts. Override with `--db /path/to/archive.sqlite`. All targets and readings are fictional training scenarios, not measurements or astronomical claims. There are no accounts, remote feeds, paid services, or API keys.

## Verify and publish

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -B -m pytest -q tests
python3 -m scripts.build_site
```

The static preview is generated in `dist/`. Serve it with `python3 -m http.server 8753 --directory dist` and open http://127.0.0.1:8753/?demo=1 to exercise the browser-only experience. Main-only GitHub Actions verifies the full application, builds the preview, and deploys it to Pages; no tests run on pull requests.

## Built with p8

A team of agents shares one checkout, claiming cards and editing through scratch spaces. Observatory simulation, investigation storage, console assets, HTTP transport, and publication have separate ownership. Contracts, card activity, decisions and meaningful spec commits remain in Git and the p8 board.
