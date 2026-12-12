"""Input limits keep saved investigations well-formed and bounded."""
import math
import re
from typing import Literal
from night_signal.archive.interface import InvestigationDraft


def text(value: str, name: str, limit: int, required: bool = False) -> str:
    if not isinstance(value, str) or len(value) > limit:
        raise ValueError("%s must be text of at most %d characters" % (name, limit))
    if required and not value.strip():
        raise ValueError("%s is required" % name)
    return value.strip() if required else value


def number(value: float, name: str, low: float, high: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (float, int)):
        raise ValueError("%s must be a number" % name)
    if not math.isfinite(value) or not low <= value <= high:
        raise ValueError("%s is outside its allowed range" % name)
    return float(value)


def state(value: str) -> Literal["open", "resolved"]:
    if value == "open":
        return "open"
    if value == "resolved":
        return "resolved"
    raise ValueError("Status must be open or resolved")


def draft(value: InvestigationDraft) -> InvestigationDraft:
    ident = text(value.target_id, "target_id", 80, True)
    if not re.fullmatch(r"[a-z0-9_-]+", ident):
        raise ValueError("Invalid target_id")
    return InvestigationDraft(ident, text(value.title, "title", 160, True),
                              text(value.notes, "notes", 10000),
                              number(value.observed_at, "observed_at", 0, 86400),
                              number(value.frequency, "frequency", 1400, 1440),
                              number(value.snr, "snr", 0, 1000))
