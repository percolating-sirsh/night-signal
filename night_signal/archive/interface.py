"""Durable investigation contract. build(path: str) -> Archive.

SQLite storage survives a new build(path). Use a new connection per operation.
"""
from dataclasses import dataclass
from typing import Literal, Protocol

@dataclass(frozen=True)
class InvestigationDraft:
    target_id: str
    title: str
    notes: str
    observed_at: float
    frequency: float
    snr: float

@dataclass(frozen=True)
class Investigation:
    id: str
    target_id: str
    title: str
    notes: str
    status: Literal["open", "resolved"]
    created_at: str
    observed_at: float
    frequency: float
    snr: float

class Archive(Protocol):
    """Invalid input raises ValueError; updating an unknown id raises KeyError."""
    def list(self) -> tuple[Investigation, ...]: ...
    def create(self, draft: InvestigationDraft) -> Investigation: ...
    def update(self, investigation_id: str, notes: str, status: str) -> Investigation: ...
