"""Export the explicitly labelled browser demo from the real composition root."""
import json
from pathlib import Path
import shutil
from night_signal.app import export_demo


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    source = root / "night_signal" / "console" / "_impl" / "static"
    destination = root / "dist"
    if not (source / "index.html").is_file():
        raise SystemExit("Console index.html is missing; build the console before publication")
    destination.mkdir(exist_ok=True)
    (destination / "index.html").write_bytes((source / "index.html").read_bytes())
    assets = destination / "assets"
    assets.mkdir(exist_ok=True)
    for path in source.iterdir():
        if path.is_file() and path.name != "index.html":
            shutil.copy2(path, assets / path.name)
    (destination / "demo-data.json").write_text(json.dumps(export_demo(), indent=2) + "\n")
    (destination / ".nojekyll").write_text("")
    print("Night Signal preview exported to dist/; investigations use browser storage")


if __name__ == "__main__":
    main()
