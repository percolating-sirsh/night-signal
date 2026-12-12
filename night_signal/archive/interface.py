"""Contract for Archive. The design stage writes this file. Agents read it and never change it.

Build signature: night_signal.archive._impl.build() -> Archive
"""
from typing import Protocol


class Archive(Protocol):
    """Replace this with the operations Archive offers. Each one needs a clause in the commit that adds it."""
