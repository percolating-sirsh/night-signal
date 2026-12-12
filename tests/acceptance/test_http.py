"""Exercise the actual HTTP transport, including browser-origin and invalid-input boundaries."""
from contextlib import contextmanager
from http.client import HTTPConnection
import json
from pathlib import Path
from threading import Thread
from typing import Iterator
from fakes.console import build as fake_console
from night_signal.server.api import Services
from night_signal.server.http import ApiServer
from tests.util import real


@contextmanager
def running(path: Path) -> Iterator[HTTPConnection]:
    archive = real("archive")(str(path))
    server = ApiServer(("127.0.0.1", 0), Services(real("observatory")(), archive), fake_console())
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    connection = HTTPConnection("127.0.0.1", server.server_port, timeout=3)
    try:
        yield connection
    finally:
        connection.close()
        server.shutdown()
        thread.join()
        server.server_close()


def request(connection: HTTPConnection, method: str, path: str, payload: object = None,
            origin: str = "") -> tuple[int, object]:
    headers = {"Content-Type": "application/json"}
    if origin:
        headers["Origin"] = origin
    connection.request(method, path, json.dumps(payload) if payload is not None else None, headers)
    response = connection.getresponse()
    return response.status, json.loads(response.read())


def test_http_archive_roundtrip(tmp_path: Path) -> None:
    """ACC-1: A recorded observation can be annotated and survives server restart."""
    path = tmp_path / "observations.sqlite"
    with running(path) as connection:
        draft = {"target_id": "vela", "title": "A narrow pulse", "notes": "", "observed_at": 24, "frequency": 1420.4, "snr": 18.4}
        status, row = request(connection, "POST", "/api/investigations", draft)
        assert status == 201
        status, changed = request(connection, "PATCH", "/api/investigations/" + row["id"], {"notes": "Repeat verified", "status": "resolved"})
        assert status == 200 and changed["status"] == "resolved"
    with running(path) as connection:
        status, saved = request(connection, "GET", "/api/investigations")
        assert status == 200 and saved["investigations"][0]["notes"] == "Repeat verified"


def test_http_boundary_rejections(tmp_path: Path) -> None:
    """ACC-1: Invalid and foreign-origin mutations are rejected without records."""
    with running(tmp_path / "observations.sqlite") as connection:
        status, snapshot = request(connection, "GET", "/api/snapshot?elapsed=40&target=vela&frequency=1420.4&gain=65")
        assert status == 200 and 50 <= snapshot["confidence"] <= 100
        assert request(connection, "GET", "/api/snapshot?elapsed=nan")[0] == 400
        assert request(connection, "POST", "/api/investigations", [], "https://foreign.example")[0] == 400
        assert request(connection, "POST", "/api/investigations", ["invalid"])[0] == 400
        assert request(connection, "PATCH", "/api/investigations/missing", {"notes": "", "status": "open"})[0] == 404
        assert request(connection, "GET", "/api/investigations")[1] == {"investigations": []}
        assert request(connection, "GET", "/api/health")[1] == {"status": "ok", "simulation": True}


def test_real_console_http_paths(tmp_path: Path) -> None:
    """ACC-1: Real console root and module assets are served while traversal is refused."""
    console = real("console")()
    archive = real("archive")(str(tmp_path / "observations.sqlite"))
    server = ApiServer(("127.0.0.1", 0), Services(real("observatory")(), archive), console)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    connection = HTTPConnection("127.0.0.1", server.server_port, timeout=3)
    try:
        for path, mime in [("/", "text/html"), ("/assets/style.css", "text/css"), ("/assets/app.js", "javascript")]:
            connection.request("GET", path)
            response = connection.getresponse()
            assert response.status == 200 and mime in response.getheader("Content-Type", "")
            assert response.read()
        connection.request("GET", "/assets/%2e%2e/interface.py")
        response = connection.getresponse()
        assert response.status == 404
        response.read()
    finally:
        connection.close()
        server.shutdown()
        thread.join()
        server.server_close()
