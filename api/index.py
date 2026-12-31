import os
import sys
from pathlib import Path
from fastapi.responses import RedirectResponse

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "backend"
if BACKEND.exists() and str(BACKEND) not in sys.path:
    sys.path.insert(0, str(BACKEND))

if os.environ.get("VERCEL") and not os.environ.get("DATABASE_URL"):
    os.environ["DATABASE_URL"] = "sqlite:////tmp/murshid.db"

from app.main import app  # noqa: E402

if not any(getattr(r, "path", None) == "/" for r in app.routes):
    @app.get("/", include_in_schema=False)
    def root():
        return RedirectResponse(url="/docs")
