"""Serve the low-cortisol pages, public synthetic examples, and browser analysis assets.

    .venv/bin/python -m uvicorn web.app:app --port 8000      then open http://localhost:8000

Routes
    GET  /                    the landing page with the quick screening (web/site/index.html)
    GET  /kelas               the class analysis (web/site/kelas.html; kelas.js renders everything)
    GET  /metode              method, formulas and validation (the only place with TOPSIS terms)
    GET  /privasi             what is and is not stored
    GET  /api/skrining/pertanyaan   the 17 screening questions in five steps
    GET  /api/meta            data sources, weight profiles, form fields, defaults
    GET  /api/kelas           ranked list of a built-in synthetic data source
    GET  /api/siswa/{id}      synthetic example student detail
    GET  /ekspor.csv          flagged synthetic examples
    GET  /healthz             browser asset readiness

Settings travel as query parameters: src, bobot, w_C1..w_C8, tinggi (% of class), sedang (% of class).
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

import pandas as pd
from starlette.applications import Starlette
from starlette.datastructures import MutableHeaders
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from spk import explain, recommend, screening
from spk.criteria import CRITERIA, FEATURE_BY_KEY, PREDICTION
from spk.topsis import topsis

from .analysis import Settings, class_list, flagged_csv, source_meta, student_detail
from .state import PROFILE_LABELS, AppState

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "browser_assets"
templates = Jinja2Templates(directory=HERE / "templates")
STATE: AppState | None = None


def state() -> AppState:
    global STATE
    if STATE is None:
        STATE = AppState()
    return STATE


# ---------- routes ----------

SITE = HERE / "site"


async def index(request: Request):
    return FileResponse(SITE / "index.html")


async def kelas_page(request: Request):
    return FileResponse(SITE / "kelas.html")


async def privasi(request: Request):
    return FileResponse(SITE / "privasi.html")


async def health(request: Request):
    ready = (ASSETS / "analysis.zip").is_file() and (ASSETS / "runtime" / "excel-wheels.json").is_file()
    return JSONResponse({"ready": ready}, status_code=200 if ready else 503)


async def old_method(request: Request):
    return RedirectResponse("/metode", status_code=301)


async def skrining_questions(request: Request):
    return JSONResponse({"steps": screening.questions_payload()})


async def meta(request: Request):
    return JSONResponse(source_meta(state()))


async def kelas(request: Request):
    st = state()
    return JSONResponse(class_list(st, Settings(request.query_params, st)))


async def siswa(request: Request):
    st = state()
    out = student_detail(st, Settings(request.query_params, st), request.path_params["sid"])
    return JSONResponse(out, status_code=404 if "error" in out else 200)


async def ekspor(request: Request):
    st = state()
    settings = Settings(request.query_params, st)
    name = st.dataset(settings.src).name.replace(" ", "_").lower()
    return Response(flagged_csv(st, settings), media_type="text/csv; charset=utf-8",
                    headers={"Content-Disposition": f'attachment; filename="perlu_perhatian_{name}.csv"'})


# ---------- method page ----------

HAND_X = pd.DataFrame({"K1": [6, 8, 5, 7], "K2": [7, 3, 8, 5], "K3": [4, 6, 2, 5]}, index=list("ABCD"))
HAND_W = {"K1": 0.5, "K2": 0.3, "K3": 0.2}
HAND_KINDS = {"K1": "cost", "K2": "benefit", "K3": "benefit"}


def num(x, digits: int = 3) -> str:
    return f"{x:,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")


templates.env.filters["num"] = num


async def method(request: Request):
    st = state()
    card = st.model.card
    importance = sorted(card["feature_importance"].items(), key=lambda kv: -kv[1])
    return templates.TemplateResponse(request, "method.html", {
        "criteria": CRITERIA, "card": card, "val": st.validation, "profiles": PROFILE_LABELS,
        "comparison": list(st.comparison.values()) if st.comparison else None,
        "fairness": st.fairness, "sens": st.sensitivity_summary,
        "equal": 1 / len(CRITERIA), "data_weights": st.data_weights, "expert_weights": None,
        "importance": [(FEATURE_BY_KEY[k].label, v) for k, v in importance],
        "hand": topsis(HAND_X, HAND_W, HAND_KINDS), "hand_x": HAND_X, "hand_w": HAND_W, "hand_kinds": HAND_KINDS,
        "high": round(explain.DEFAULT_HIGH_SHARE * 100), "mid": round(explain.DEFAULT_MID_SHARE * 100),
        "referral": recommend.REFERRAL, "prediction": PREDICTION, "reference": st.reference,
    })


async def not_found(request: Request, exc):
    if request.url.path.startswith("/api/"):
        return JSONResponse({"error": "tidak ditemukan"}, status_code=404)
    return Response("Halaman tidak ditemukan.", status_code=404, media_type="text/plain; charset=utf-8")


@asynccontextmanager
async def lifespan(_app):
    state()          # load the model and data before the first request
    yield


app = Starlette(
    routes=[
        Route("/", index),
        Route("/kelas", kelas_page),
        Route("/metode", method),
        Route("/cara-perhitungan", old_method),
        Route("/privasi", privasi),
        Route("/healthz", health),
        Route("/api/skrining/pertanyaan", skrining_questions),
        Route("/api/meta", meta),
        Route("/api/kelas", kelas),
        Route("/api/siswa/{sid}", siswa),
        Route("/ekspor.csv", ekspor),
        Mount("/browser-assets", StaticFiles(directory=ASSETS, check_dir=False), name="browser-assets"),
        Mount("/", StaticFiles(directory=HERE / "site"), name="site"),
    ],
    exception_handlers={404: not_found},
    lifespan=lifespan,
)


class PrivacyHeaders:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send):
        async def send_with_headers(message: Message):
            if message["type"] == "http.response.start":
                headers = MutableHeaders(scope=message)
                headers["Content-Security-Policy"] = (
                    "connect-src 'self'; form-action 'none'; base-uri 'self'; object-src 'none'; frame-ancestors 'none'"
                )
                headers["Referrer-Policy"] = "no-referrer"
                headers["X-Content-Type-Options"] = "nosniff"
            await send(message)

        await self.app(scope, receive, send_with_headers)


app.add_middleware(PrivacyHeaders)
