from tests.util import real


def test_root_and_traversal() -> None:
    """CON2-1: The console serves its document and refuses traversal."""
    console = real("console")()
    root = console.asset("")
    assert root is not None and "text/html" in root[1] and b"Night Signal" in root[0]
    for path in ("../interface.py", "/etc/passwd", "missing.asset", "../../.p8/config.json"):
        assert console.asset(path) is None
