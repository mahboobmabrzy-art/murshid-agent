import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"

for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from backend.app.main import app as fastapi_app  # noqa: E402


class _ApiPrefixStripper:
    def __init__(self, asgi_app):
        self.app = asgi_app

    async def __call__(self, scope, receive, send):
        if scope.get("type") in ("http", "websocket"):
            path = scope.get("path", "")
            if path == "/api":
                scope = dict(scope, path="/", raw_path=b"/")
            elif path.startswith("/api/"):
                trimmed = path[4:]
                scope = dict(scope, path=trimmed, raw_path=trimmed.encode("utf-8"))
        if scope.get("type") == "http" and "debug_path" in scope.get("query_string", b"").decode():
            import json
            body = json.dumps({
                "path": scope.get("path"),
                "raw_path": scope.get("raw_path", b"").decode("utf-8", "ignore"),
                "root_path": scope.get("root_path"),
            }).encode()
            await send({"type": "http.response.start", "status": 200, "headers": [(b"content-type", b"application/json")]})
            await send({"type": "http.response.body", "body": body})
            return
        await self.app(scope, receive, send)


app = _ApiPrefixStripper(fastapi_app)
