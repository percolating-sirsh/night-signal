"""Bounded JSON input and a quiet local HTTP transport."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from urllib.parse import unquote, urlsplit
from night_signal.console.interface import Console
from night_signal.server.api import Services, get, mutate


def asset_name(path: str) -> str:
    route = unquote(urlsplit(path).path)
    if route == "/":
        return "index.html"
    name = route.removeprefix("/assets/")
    return name if route.startswith("/assets/") and "/" not in name and "\\" not in name else "../invalid"


class ApiServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address: tuple[str, int], services: Services, console: Console) -> None:
        self.services = services
        self.console = console
        super().__init__(address, Handler)


class Handler(BaseHTTPRequestHandler):
    server: ApiServer

    def log_message(self, format: str, *args: object) -> None:
        return

    def send(self, status: int, data: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "same-origin")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def json(self, status: int, value: object) -> None:
        self.send(status, json.dumps(value, allow_nan=False).encode(), "application/json; charset=utf-8")

    def do_GET(self) -> None:
        try:
            if urlsplit(self.path).path.startswith("/api/"):
                status, value = get(self.path, self.server.services)
                self.json(status, value)
            else:
                asset = self.server.console.asset(asset_name(self.path))
                if asset is None:
                    self.json(404, {"error": "Asset not found"})
                else:
                    self.send(200, asset[0], asset[1])
        except ValueError as error:
            self.json(400, {"error": str(error)})
        except (OSError, RuntimeError):
            self.json(500, {"error": "The observatory could not complete this request"})

    def body(self) -> dict[str, object]:
        origin = self.headers.get("Origin")
        if origin and origin != "http://" + self.headers.get("Host", ""):
            raise ValueError("This request must come from this observatory")
        if self.headers.get("Content-Type", "").split(";")[0].strip() != "application/json":
            raise ValueError("Use application/json")
        length = int(self.headers.get("Content-Length", "0"))
        if not 0 < length <= 16384:
            raise ValueError("JSON body must be between 1 and 16384 bytes")
        try:
            value = json.loads(self.rfile.read(length))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("Invalid JSON body") from None
        if not isinstance(value, dict) or not all(isinstance(key, str) for key in value):
            raise ValueError("JSON body must be an object")
        return value

    def change(self) -> None:
        try:
            status, value = mutate(self.command, self.path, self.body(), self.server.services)
            self.json(status, value)
        except ValueError as error:
            self.json(400, {"error": str(error)})
        except KeyError:
            self.json(404, {"error": "Investigation not found"})
        except (OSError, RuntimeError):
            self.json(500, {"error": "The archive could not save this request"})

    def do_POST(self) -> None:
        self.change()

    def do_PATCH(self) -> None:
        self.change()

    def do_HEAD(self) -> None:
        self.do_GET()
