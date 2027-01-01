import hmac
import os
from fastapi import Request
from fastapi.responses import JSONResponse

PUBLIC_PATHS = {"/", "/ui", "/health", "/docs", "/redoc", "/openapi.json"}
WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}

async def api_key_middleware(request: Request, call_next):
    expected_key = os.getenv("MURSHID_API_KEY", "").strip()
    path = request.url.path

    # إذا لم يُضبط المفتاح في البيئة المحلية بعد، لا نعطل التشغيل
    if not expected_key:
        return await call_next(request)

    # السماح بالمسارات العامة والفحص
    if path in PUBLIC_PATHS or request.method == "OPTIONS":
        return await call_next(request)

    # حماية طلبات الكتابة ومسارات البريد والتدقيق الحساسة
    if request.method in WRITE_METHODS or path.startswith(("/mail", "/audit")):
        provided_key = request.headers.get("X-API-Key", "").strip()
        if not provided_key or not hmac.compare_digest(provided_key, expected_key):
            return JSONResponse(
                status_code=401,
                content={"detail": "Unauthorized: invalid or missing X-API-Key"},
            )

    return await call_next(request)
