import asyncio
import contextlib
import json
import logging
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials
from pymongo.errors import PyMongoError
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException as StarletteHTTPException

from . import auth
from . import db as dbmod
from .bodylimit import BodySizeLimit
from .config import get_settings
from .db import close_client, ensure_indexes_forever, get_db
from .routers import admin, check, insights, lookup, reports
from .security import bearer, optional_user
from .services.classifier import ModelUnavailable, load_model, model_status

settings = get_settings()
logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
log = logging.getLogger("scamshield")
access = logging.getLogger("scamshield.access")


def _app_version() -> str:
    """The API version is the shipped model's version, read from its model card (B15)."""
    card = Path(settings.model_dir) / f"scamshield-{settings.model_version}.card.json"
    try:
        return json.loads(card.read_text())["model_version"]
    except (OSError, ValueError, KeyError):
        return settings.model_version


@asynccontextmanager
async def lifespan(app: FastAPI):
    # never block start-up on MongoDB: index creation retries in the background (A11)
    indexes = asyncio.create_task(ensure_indexes_forever())
    await run_in_threadpool(load_model)  # never raises: failures leave the API in a degraded state
    yield
    indexes.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await indexes
    await close_client()


app = FastAPI(title=settings.app_name, version=_app_version(), lifespan=lifespan,
              description="Scam / phishing message checker for Indian SMS, WhatsApp and UPI requests.")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=False,  # bearer tokens, no cookies
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.middleware("http")
async def log_requests(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    # method, path and status only - never bodies, query strings or message text
    access.info("%s %s %s %.0fms", request.method, request.url.path, response.status_code,
                (time.perf_counter() - start) * 1000)
    return response


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    h = response.headers
    h.setdefault("X-Content-Type-Options", "nosniff")
    h.setdefault("X-Frame-Options", "DENY")
    h.setdefault("Referrer-Policy", "no-referrer")
    if request.url.path.startswith("/api/"):  # /docs needs its scripts, JSON answers need nothing
        h.setdefault("Content-Security-Policy", "default-src 'none'; frame-ancestors 'none'")
        h.setdefault("Cache-Control", "no-store")  # answers can contain a user's own messages
    return response


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    return JSONResponse({"detail": exc.detail, "status": exc.status_code}, status_code=exc.status_code,
                        headers=getattr(exc, "headers", None))


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # "Value error, " is pydantic's prefix for our own validator messages; the UI shows msg as-is
    errors = [{"loc": list(e["loc"]), "msg": e["msg"].removeprefix("Value error, ")} for e in exc.errors()]
    return JSONResponse({"detail": errors, "status": 422}, status_code=422)


@app.exception_handler(ModelUnavailable)
async def model_unavailable(request: Request, exc: ModelUnavailable):
    return JSONResponse({"detail": "Message analysis is unavailable: the model is not loaded. "
                                   "UPI/link checks and reports still work.", "status": 503}, status_code=503)


@app.exception_handler(PyMongoError)
async def database_error(request: Request, exc: PyMongoError):
    log.warning("database error on %s %s: %s", request.method, request.url.path, type(exc).__name__)
    return JSONResponse({"detail": "The database is temporarily unavailable. Please try again in a minute.",
                         "status": 503}, status_code=503, headers={"Retry-After": "30"})


@app.exception_handler(Exception)
async def server_error(request: Request, exc: Exception):
    log.exception("unhandled error on %s %s", request.method, request.url.path)
    return JSONResponse({"detail": "Something went wrong on our side", "status": 500}, status_code=500)


app.add_middleware(BodySizeLimit, max_bytes=settings.max_body_bytes)

app.include_router(auth.router)
app.include_router(check.router)
app.include_router(lookup.router)
app.include_router(reports.router)
app.include_router(insights.router)
app.include_router(admin.router)


async def _db_ok() -> bool:
    try:
        await asyncio.wait_for(get_db().command("ping"), timeout=3)
        return True
    except Exception:  # noqa: BLE001 - any failure means "not connected"
        return False


@app.get("/api/health")
async def health(creds: HTTPAuthorizationCredentials | None = Depends(bearer)):
    """Public: {"status": "ok" | "degraded"} only. Details in development/test or for an admin (A11)."""
    m = model_status()
    db_ok = await _db_ok()
    ok = db_ok and m["loaded"] and dbmod.state["indexes_ready"]
    out = {"status": "ok" if ok else "degraded"}
    show = settings.env != "production"
    if not show and creds is not None and db_ok:
        user = await optional_user(creds)
        show = bool(user and user["email"] in settings.admins())
    if show:
        out |= {"db": "connected" if db_ok else "unavailable", "indexes_ready": dbmod.state["indexes_ready"],
                "db_error": dbmod.state["last_error"], "model": m["version"], "model_loaded": m["loaded"],
                "model_error": m["error"]}
    return out
