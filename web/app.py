"""The low-cortisol website: the landing page with the quick screening, the class analysis, the method page,
all driven by a small JSON API.

    .venv/bin/python -m uvicorn web.app:app --port 8000      then open http://localhost:8000

Routes
    GET  /                    the landing page with the quick screening (web/site/index.html)
    GET  /kelas               the class analysis (web/site/kelas.html; kelas.js renders everything)
    GET  /metode              method, formulas and validation (the only place with TOPSIS terms)
    GET  /privasi             what is and is not stored
    GET  /api/skrining/pertanyaan   the 17 screening questions in five steps
    POST /api/skrining        one student's answers (JSON, choices as 1-based codes) -> result
    GET  /api/meta            data sources, weight profiles, form fields, defaults
    GET  /api/kelas           ranked list of a data source
    GET  /api/siswa/{id}      one student's detail
    POST /api/cek             check a single student (JSON body with the 11 features)
    POST /api/unggah          upload a class (CSV/Excel, student table or questionnaire export)
    GET  /ekspor.csv          students needing attention (Tinggi or referral), as CSV

Settings travel as query parameters: src, bobot, w_C1..w_C8, tinggi (% of class), sedang (% of class).
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

import numpy as np
import pandas as pd
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, RedirectResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

from spk import explain, recommend, screening, sensitivity, validation
from spk.criteria import CRITERIA, FEATURE_BY_KEY, FEATURES, PREDICTION
from spk.data.repository import from_upload
from spk.pipeline import NEW_STUDENT_ID, CohortResult
from spk.topsis import topsis

from .state import PROFILE_LABELS, AppState

HERE = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=HERE / "templates")
STATE: AppState | None = None
BINS = 20


def state() -> AppState:
    global STATE
    if STATE is None:
        STATE = AppState()
    return STATE


# ---------- settings from the query string ----------

class Settings:
    def __init__(self, request: Request):
        qp = request.query_params
        st = state()
        self.src = qp.get("src", "demo")
        if self.src not in dict(st.sources()):
            self.src = "demo"
        self.profile = qp.get("bobot", "equal")
        if not st.available_profiles().get(self.profile):
            self.profile = "equal"
        custom = {}
        for c in CRITERIA:
            try:
                custom[c.code] = max(0.0, float(qp.get(f"w_{c.code}", "1")))
            except ValueError:
                custom[c.code] = 1.0
        if sum(custom.values()) <= 0:
            custom = {c.code: 1.0 for c in CRITERIA}
        self.weights = st.profile(self.profile, custom)
        self.high = _share(qp.get("tinggi"), explain.DEFAULT_HIGH_SHARE, 0.05, 0.5)
        self.mid = min(_share(qp.get("sedang"), explain.DEFAULT_MID_SHARE, 0.0, 0.8), 1 - self.high)


def _share(raw, default: float, lo: float, hi: float) -> float:
    try:
        return float(np.clip(float(raw) / 100, lo, hi)) if raw not in (None, "") else default
    except ValueError:
        return default


def cohort(s: Settings) -> CohortResult:
    return state().cohort(s.src, s.weights, s.high)


# ---------- payloads ----------

def list_payload(res: CohortResult, s: Settings) -> dict:
    t = res.topsis
    lv = explain.levels(t.closeness, s.high, s.mid)
    sc = explain.score(t.closeness)
    factor = explain.top_factor(res)
    action = explain.short_action(res)
    order = t.table().index
    students = [{"id": str(i), "rank": int(t.rank[i]), "score": float(sc[i]), "level": lv[i],
                 "referral": bool(res.recs.at[i, "referral"]), "factor": factor[i], "action": action[i]}
                for i in order]
    counts = lv.value_counts()
    return {"students": students,
            "summary": {"n": len(order), **{k: int(counts.get(k, 0)) for k in explain.LEVELS},
                        "rujukan": int(res.recs["referral"].sum())}}


def _student_sensitivity(res: CohortResult, sid: str) -> dict:
    sens = sensitivity.student(res, sid)
    changed = int(sens["changed"].sum())
    criteria_rows = []
    for c in CRITERIA:
        sub = sens[sens["code"] == c.code].set_index("delta")
        criteria_rows.append({
            "code": c.code,
            "label": explain.PLAIN_LABELS.get(c.key, c.label),
            "scenarios": [
                {"delta": int(round(d * 100)), "label": str(sub.at[d, "label"]),
                 "rank": int(sub.at[d, "rank"]), "changed": bool(sub.at[d, "changed"])}
                for d in sensitivity.DELTAS
            ],
        })
    return {"changed": changed, "total": int(len(sens)), "criteria": criteria_rows}


def detail_payload(res: CohortResult, sid: str, s: Settings, group_label: str,
                   group_noun: str = "kelompok", group_this: str = "kelompok ini") -> dict:
    t = res.topsis
    lv = explain.levels(t.closeness, s.high, s.mid)
    sc = explain.score(t.closeness)
    others = sc.drop(sid)
    counts, _ = np.histogram(sc, bins=BINS, range=(0, 100))
    hi_cut = float(np.quantile(sc, 1 - s.high))
    mid_cut = float(np.quantile(sc, 1 - s.high - s.mid)) if s.mid > 0 else None
    return {
        "id": sid, "rank": int(t.rank[sid]), "n": int(len(t.rank)), "score": float(sc[sid]), "level": lv[sid],
        "referral": bool(res.recs.at[sid, "referral"]),
        "factors": explain.drivers(res, sid, group=group_noun),
        "actions": explain.actions(res, sid, group=group_this),
        "criteria": explain.criteria_profile(res, sid),
        "sensitivity": _student_sensitivity(res, sid),
        "compare": {"group": group_label, "below": float((others < sc[sid]).mean()) if len(others) else 0.0,
                    "bins": counts.tolist(), "cut_high": hi_cut, "cut_mid": mid_cut,
                    "points": sc.tolist() if len(sc) <= 200 else None},
    }


# ---------- routes ----------

SITE = HERE / "site"


async def index(request: Request):
    return FileResponse(SITE / "index.html")


async def kelas_page(request: Request):
    return FileResponse(SITE / "kelas.html")


async def privasi(request: Request):
    return FileResponse(SITE / "privasi.html")


async def old_method(request: Request):
    return RedirectResponse("/metode", status_code=301)


async def skrining_questions(request: Request):
    return JSONResponse({"steps": screening.questions_payload()})


async def skrining(request: Request):
    """One student's answers -> the student ranked against the reference data (nothing is stored)."""
    s = Settings(request)
    try:
        if request.headers.get("content-type", "").startswith("application/json"):
            body = await request.json()
        else:
            body = dict(await request.form())
    except ValueError:
        return JSONResponse({"error": "Jawaban tidak terbaca."}, status_code=400)
    items, errors = screening.parse_answers(body if isinstance(body, dict) else {})
    if errors:
        return JSONResponse({"errors": errors}, status_code=422)
    res = state().assess(screening.features(items), s.weights, s.high)
    n_ref = f"{len(res.topsis.rank) - 1:,}".replace(",", ".")
    out = detail_payload(res, NEW_STUDENT_ID, s, f"{n_ref} siswa data pembanding",
                         group_noun="data pembanding", group_this="data pembanding")
    out["id"] = "Siswa baru"
    out["anxiety"] = float(res.students.at[NEW_STUDENT_ID, PREDICTION])
    return JSONResponse(out)


async def meta(request: Request):
    st = state()
    ref = st.reference.frame
    return JSONResponse({
        "sources": [{"key": k, "name": d.name, "dummy": d.is_dummy, "n": len(d.frame)} for k, d in st.sources()],
        "profiles": [{"key": k, "label": lab, "available": st.available_profiles()[k]}
                     for k, lab in PROFILE_LABELS.items()],
        "criteria": [{"code": c.code, "label": c.label} for c in CRITERIA],
        "fields": [{"key": f.key, "label": f.label, "unit": f.unit, "low": f.low, "high": f.high,
                    "default": (None if f.key == "gender" else round(float(ref[f.key].median()), 1))}
                   for f in FEATURES],
        "defaults": {"tinggi": round(explain.DEFAULT_HIGH_SHARE * 100), "sedang": round(explain.DEFAULT_MID_SHARE * 100)},
        "reference": {"name": st.reference.name, "n": len(ref)},
    })


async def kelas(request: Request):
    s = Settings(request)
    data = state().dataset(s.src)
    res = cohort(s)
    out = list_payload(res, s)
    out["source"] = {
        "key": s.src, "name": data.name, "dummy": data.is_dummy,
        "dropped": len(data.report.get("dropped_ids", [])),
        "duplicates": int(data.report.get("duplicates_removed", 0)),
        "straight_lining": int(data.report.get("straight_lining_rows", 0)),
    }
    out["batch_eval"] = validation.batch_evaluation(res.students, res.topsis.closeness)
    return JSONResponse(out)


async def siswa(request: Request):
    s = Settings(request)
    res = cohort(s)
    sid = request.path_params["sid"]
    if sid not in res.topsis.closeness.index:
        return JSONResponse({"error": f"Siswa {sid} tidak ada di data ini."}, status_code=404)
    return JSONResponse(detail_payload(res, sid, s, "kelompok ini"))


async def cek(request: Request):
    s = Settings(request)
    try:
        body = await request.json()
    except ValueError:
        return JSONResponse({"error": "Data tidak terbaca."}, status_code=400)
    values, errors = {}, []
    for f in FEATURES:
        raw = body.get(f.key)
        if f.key == "gender":
            if raw not in ("Female", "Male", "Other"):
                errors.append(f"{f.label}: pilih salah satu")
            values[f.key] = raw
            continue
        try:
            v = float(str(raw).replace(",", "."))
        except (TypeError, ValueError):
            errors.append(f"{f.label}: isi dengan angka")
            continue
        if not f.low <= v <= f.high:
            errors.append(f"{f.label}: antara {f.low:g} dan {f.high:g}")
        values[f.key] = v
    if errors:
        return JSONResponse({"errors": errors}, status_code=422)
    res = state().assess(values, s.weights, s.high)
    n_ref = f"{len(res.topsis.rank) - 1:,}".replace(",", ".")
    out = detail_payload(res, NEW_STUDENT_ID, s, f"{n_ref} siswa data pembanding",
                         group_noun="data pembanding", group_this="data pembanding")
    out["id"] = "Siswa baru"
    return JSONResponse(out)


async def unggah(request: Request):
    form = await request.form()
    file = form.get("berkas")
    try:
        if file is None or not getattr(file, "filename", ""):
            raise ValueError("pilih berkas .csv atau .xlsx")
        data = from_upload(await file.read(), file.filename)
    except Exception as err:  # message shown in the settings panel; nothing is stored
        return JSONResponse({"error": str(err)[:300]}, status_code=422)
    src = state().add_upload(data)
    return JSONResponse({
        "src": src, "name": data.name, "n": len(data.frame),
        "dropped": len(data.report.get("dropped_ids", [])),
        "duplicates": int(data.report.get("duplicates_removed", 0)),
        "straight_lining": int(data.report.get("straight_lining_rows", 0)),
    })


async def ekspor(request: Request):
    s = Settings(request)
    res = cohort(s)
    t = res.topsis
    lv = explain.levels(t.closeness, s.high, s.mid)
    sc = explain.score(t.closeness)
    flagged = [i for i in t.table().index if lv[i] == "tinggi" or res.recs.at[i, "referral"]]
    rows = []
    for i in flagged:
        rows.append({"peringkat": int(t.rank[i]), "id_siswa": i, "prioritas": explain.LEVEL_LABELS[lv[i]],
                     "skor": float(sc[i]), "rujukan": "ya" if res.recs.at[i, "referral"] else "tidak",
                     "tindakan_disarankan": "; ".join(a["title"] for a in explain.actions(res, i)),
                     "faktor_utama": "; ".join(f"{x['label']} ({x['detail']})" for x in explain.drivers(res, i))})
    csv = pd.DataFrame(rows, columns=["peringkat", "id_siswa", "prioritas", "skor", "rujukan",
                                      "tindakan_disarankan", "faktor_utama"]).to_csv(index=False)
    name = state().dataset(s.src).name.replace(" ", "_").lower()
    return Response("﻿" + csv, media_type="text/csv; charset=utf-8",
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
        "equal": 1 / len(CRITERIA), "data_weights": st.data_weights, "expert_weights": st.expert_weights,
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
        Route("/api/skrining/pertanyaan", skrining_questions),
        Route("/api/skrining", skrining, methods=["POST"]),
        Route("/api/meta", meta),
        Route("/api/kelas", kelas),
        Route("/api/siswa/{sid}", siswa),
        Route("/api/cek", cek, methods=["POST"]),
        Route("/api/unggah", unggah, methods=["POST"]),
        Route("/ekspor.csv", ekspor),
        Mount("/", StaticFiles(directory=HERE / "site"), name="site"),
    ],
    exception_handlers={404: not_found},
    lifespan=lifespan,
)
