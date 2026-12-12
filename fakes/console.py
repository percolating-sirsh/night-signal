"""Console fake used before assets are built."""
from night_signal.console.interface import Console

class FakeConsole:
    def asset(self, name: str) -> tuple[bytes, str] | None:
        return (b"<!doctype html><title>Night Signal</title>", "text/html; charset=utf-8") if name in ("", "/", "index.html") else None

def build() -> Console:
    return FakeConsole()
