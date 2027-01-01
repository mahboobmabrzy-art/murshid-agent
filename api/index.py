import sys
from pathlib import Path
from urllib.parse import parse_qsl, urlencode

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"

for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from backend.app.main import app as fastapi_app  # noqa: E402


class _VercelPathNormalizer:
    def __init__(self, asgi_app):
        self.app = asgi_app

    async def __call__(self, scope, receive, send):
        if scope.get("type") in ("http", "websocket"):
            raw_qs = scope.get("query_string", b"").decode("latin-1")
            pairs = parse_qsl(raw_qs, keep_blank_values=True)
            vpath = None
            kept = []
            for k, v in pairs:
                if k == "__vpath":
                    vpath = v
                else:
                    kept.append((k, v))

            if vpath is not None:
                norm = "/" + vpath.lstrip("/")
                if norm.startswith("/api/"):
                    norm = norm[4:]
                elif norm == "/api":
                    norm = "/"
                new_qs = urlencode(kept).encode("latin-1")
                scope = dict(scope, path=norm, raw_path=norm.encode("utf-8"), query_string=new_qs)
            else:
                path = scope.get("path", "")
                if path in ("/index.py", "/api/index.py", "/api"):
                    scope = dict(scope, path="/", raw_path=b"/")
                elif path.startswith("/api/"):
                    trimmed = path[4:]
                    scope = dict(scope, path=trimmed, raw_path=trimmed.encode("utf-8"))

        await self.app(scope, receive, send)


app = _VercelPathNormalizer(fastapi_app)
