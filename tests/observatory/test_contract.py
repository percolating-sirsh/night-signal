"""Contract tests for Observatory. Each docstring starts with the clause it tests."""
from tests.util import real


def test_observatory_is_built():
    """OBS-0: observatory exposes build()."""
    assert callable(real("observatory"))
