"""In-memory archive fake for composition; durability is tested on real storage."""
from dataclasses import replace
from night_signal.archive.interface import Archive, Investigation, InvestigationDraft

class FakeArchive:
    def __init__(self) -> None:
        self.rows: list[Investigation] = []

    def list(self) -> tuple[Investigation, ...]:
        return tuple(reversed(self.rows))

    def create(self, draft: InvestigationDraft) -> Investigation:
        if not draft.title.strip() or not draft.target_id.strip():
            raise ValueError("A title and target are required")
        row = Investigation(str(len(self.rows) + 1), draft.target_id, draft.title, draft.notes, "open",
                            "2026-12-12T00:00:00Z", draft.observed_at, draft.frequency, draft.snr)
        self.rows.append(row)
        return row

    def update(self, investigation_id: str, notes: str, status: str) -> Investigation:
        if status not in ("open", "resolved"):
            raise ValueError("Invalid status")
        for index, row in enumerate(self.rows):
            if row.id == investigation_id:
                updated = replace(row, notes=notes, status=status)
                self.rows[index] = updated
                return updated
        raise KeyError(investigation_id)

def build(path: str) -> Archive:
    return FakeArchive()
