"""Console asset contract. build() -> Console.

Assets live beside implementation in static/. No network fetch is needed.
"""
from typing import Protocol

class Console(Protocol):
    """Unknown assets and traversal return None. Root serves index.html."""
    def asset(self, name: str) -> tuple[bytes, str] | None: ...
