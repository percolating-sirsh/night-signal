"""Composition root and local server entry point."""
import argparse
from dataclasses import asdict
from pathlib import Path
from night_signal.archive._impl import build as build_archive
from night_signal.console._impl import build as build_console
from night_signal.observatory._impl import build as build_observatory
from night_signal.server.api import Services
from night_signal.server.http import ApiServer


def build_server(host: str = "127.0.0.1", port: int = 8752, db: str = ".data/night-signal.sqlite") -> ApiServer:
    """Wire real modules once. Only the composition root imports implementations."""
    Path(db).parent.mkdir(parents=True, exist_ok=True)
    return ApiServer((host, port), Services(build_observatory(), build_archive(db)), build_console())


def export_demo() -> dict[str, object]:
    """Snapshot the real simulation for an explicitly labelled static preview."""
    source = build_observatory()
    targets = source.targets()
    return {"targets": [asdict(target) for target in targets],
            "snapshots": {target.id: asdict(source.snapshot(40, target.id, target.frequency, 65)) for target in targets}}


def main() -> None:
    parser = argparse.ArgumentParser(description="Night Signal · synthetic deep-space observatory")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=8752, type=int)
    parser.add_argument("--db", default=".data/night-signal.sqlite")
    args = parser.parse_args()
    server = build_server(args.host, args.port, args.db)
    print(f"Night Signal · http://{args.host}:{server.server_port} · simulated observations", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
