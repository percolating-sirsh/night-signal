"""The observatory console, served as a small collection of static assets."""
from pathlib import Path

from night_signal.console.interface import Console


class Assets:
    """Resolve only direct files in the static asset directory."""

    def asset(self, name: str) -> tuple[bytes, str] | None:
        if not name:
            name = "index.html"
        if "/" in name or "\\" in name or name.startswith("."):
            return None
        path = Path(__file__).parent / "static" / name
        types = {".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8", ".js": "text/javascript; charset=utf-8"}
        if path.suffix not in types or not path.is_file():
            return None
        return path.read_bytes(), types[path.suffix]


def build() -> Console:
    """Build the asset provider without opening a file until requested."""
    return Assets()
