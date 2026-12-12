"""Contract for Observatory. The design stage writes this file. Agents read it and never change it.

Build signature: night_signal.observatory._impl.build() -> Observatory
"""
from typing import Protocol


class Observatory(Protocol):
    """Replace this with the operations Observatory offers. Each one needs a clause in the commit that adds it."""
