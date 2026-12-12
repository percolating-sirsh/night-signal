"""Explicit HTTP routes around injected domain services."""
from dataclasses import asdict, dataclass
import math
from urllib.parse import parse_qs, urlsplit
from night_signal.archive.interface import Archive, InvestigationDraft
from night_signal.observatory.interface import Observatory


@dataclass(frozen=True)
class Services:
    observatory: Observatory
    archive: Archive


def number(value: object, name: str, low: float, high: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (str, float, int)):
        raise ValueError(f"{name} must be a number")
    try:
        result = float(value)
    except (ValueError, OverflowError):
        raise ValueError(f"{name} must be a number") from None
    if not math.isfinite(result) or not low <= result <= high:
        raise ValueError(f"{name} must be between {low:g} and {high:g}")
    return result


def text(value: object, name: str, maximum: int, required: bool = True) -> str:
    if not isinstance(value, str) or len(value) > maximum or (required and not value.strip()):
        raise ValueError(f"{name} must be text up to {maximum} characters")
    return value.strip() if required else value


def draft(body: dict[str, object], services: Services) -> InvestigationDraft:
    target = text(body.get("target_id"), "target_id", 80)
    if target not in {item.id for item in services.observatory.targets()}:
        raise ValueError("Unknown target")
    return InvestigationDraft(target, text(body.get("title"), "title", 120),
                              text(body.get("notes", ""), "notes", 4000, False),
                              number(body.get("observed_at"), "observed_at", 0, 86400),
                              number(body.get("frequency"), "frequency", 1400, 1440),
                              number(body.get("snr"), "snr", -1000, 1000))


def get(path: str, services: Services) -> tuple[int, object]:
    url = urlsplit(path)
    query = parse_qs(url.query)
    if url.path == "/api/health":
        return 200, {"status": "ok", "simulation": True}
    if url.path == "/api/targets":
        return 200, {"targets": [asdict(row) for row in services.observatory.targets()]}
    if url.path == "/api/investigations":
        return 200, {"investigations": [asdict(row) for row in services.archive.list()]}
    if url.path == "/api/snapshot":
        frame = services.observatory.snapshot(
            number(query.get("elapsed", ["0"])[0], "elapsed", 0, 86400),
            query.get("target", ["vela"])[0],
            number(query.get("frequency", ["1420.4"])[0], "frequency", 1400, 1440),
            number(query.get("gain", ["65"])[0], "gain", 0, 100))
        return 200, asdict(frame)
    return 404, {"error": "Unknown API route"}


def mutate(method: str, path: str, body: dict[str, object], services: Services) -> tuple[int, object]:
    route = urlsplit(path).path
    if method == "POST" and route == "/api/investigations":
        return 201, asdict(services.archive.create(draft(body, services)))
    if method == "PATCH" and route.startswith("/api/investigations/"):
        status = text(body.get("status"), "status", 20)
        if status not in ("open", "resolved"):
            raise ValueError("status must be open or resolved")
        notes = text(body.get("notes", ""), "notes", 4000, False)
        return 200, asdict(services.archive.update(route.rsplit("/", 1)[1], notes, status))
    return 404, {"error": "Unknown API route"}
