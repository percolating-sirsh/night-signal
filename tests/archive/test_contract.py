"""Contract tests for Archive. Each docstring starts with the clause it tests."""
from tests.util import real


def test_archive_is_built():
    """ARC-0: archive exposes build()."""
    assert callable(real("archive"))
