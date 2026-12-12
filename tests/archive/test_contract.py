from pathlib import Path
import pytest
from night_signal.archive.interface import InvestigationDraft
from tests.util import real


def test_persistent_investigation(tmp_path: Path) -> None:
    """ARC-1: Recorded observations and annotation survive reopening storage."""
    make = real("archive")
    path = str(tmp_path / "archive.sqlite")
    archive = make(path)
    row = archive.create(InvestigationDraft("vela", "A narrow-band pulse", "First note", 20, 1420.4, 18.4))
    archive.update(row.id, "Confirmed synthetic repeat", "resolved")
    saved = make(path).list()[0]
    assert saved.id == row.id and saved.notes == "Confirmed synthetic repeat" and saved.status == "resolved"
    assert saved.frequency == 1420.4 and saved.observed_at == 20


def test_invalid_record_is_not_written(tmp_path: Path) -> None:
    """ARC-2: Invalid input and missing updates do not create records."""
    archive = real("archive")(str(tmp_path / "archive.sqlite"))
    with pytest.raises(ValueError):
        archive.create(InvestigationDraft("vela", "", "", 0, 1420.4, 1))
    with pytest.raises(KeyError):
        archive.update("missing", "note", "open")
    assert archive.list() == ()
