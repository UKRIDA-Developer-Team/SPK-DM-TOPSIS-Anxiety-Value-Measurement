"""The page, the JSON API and the method page, through the real ASGI app (no extra test client needed)."""
import asyncio
import json
from urllib.parse import urlencode
from zipfile import ZipFile

import numpy as np
import pytest

from scripts.build_browser import bundle
from spk import screening
from spk.data.repository import SAMPLE_EXPORT_PATH
from web import analysis, browser
from web import app as webapp


def call(method: str, path: str, query: dict | None = None, body: bytes = b"", headers=()):
    scope = {"type": "http", "method": method, "path": path, "raw_path": path.encode(),
             "query_string": urlencode(query or {}).encode(), "headers": [(k.encode(), v.encode()) for k, v in headers],
             "http_version": "1.1", "scheme": "http", "server": ("test", 80), "client": ("test", 1), "root_path": ""}
    out = {"status": None, "headers": {}, "body": b""}
    sent = False

    async def receive():
        nonlocal sent
        if not sent:
            sent = True
            return {"type": "http.request", "body": body, "more_body": False}
        return {"type": "http.disconnect"}

    async def send(msg):
        if msg["type"] == "http.response.start":
            out["status"] = msg["status"]
            out["headers"] = {k.decode(): v.decode() for k, v in msg["headers"]}
        elif msg["type"] == "http.response.body":
            out["body"] += msg.get("body", b"")

    asyncio.run(webapp.app(scope, receive, send))
    return out


def get_json(path, query=None):
    r = call("GET", path, query)
    assert r["status"] == 200, r["body"][:300]
    return json.loads(r["body"])


@pytest.fixture(scope="module", autouse=True)
def loaded():
    webapp.state()


def test_page_shell_has_no_method_jargon():
    landing = call("GET", "/")
    assert landing["status"] == 200 and b"data-skr-form" in landing["body"]
    listing = call("GET", "/kelas")
    html = listing["body"].decode()
    assert listing["status"] == 200 and 'id="rows"' in html
    for word in ("TOPSIS", "Cᵢ", "A⁺", "SPK"):
        assert word not in html


def test_meta():
    m = get_json("/api/meta")
    assert {s["key"] for s in m["sources"]} >= {"demo", "ref"}
    assert len(m["fields"]) == 11 and len(m["criteria"]) == 8
    assert m["defaults"] == {"tinggi": 20, "sedang": 30}


def test_class_list_defaults():
    d = get_json("/api/kelas")
    assert d["source"]["dummy"] and d["summary"]["n"] == 12
    assert d["summary"]["tinggi"] + d["summary"]["sedang"] + d["summary"]["rendah"] == 12
    assert [s["rank"] for s in d["students"]] == sorted(s["rank"] for s in d["students"])
    first = d["students"][0]
    assert set(first) == {"id", "rank", "score", "level", "referral", "factor", "action"}
    assert first["level"] == "tinggi"


def test_thresholds_and_weights_change_the_result():
    wide = get_json("/api/kelas", {"tinggi": 50, "sedang": 20})
    assert wide["summary"]["tinggi"] == 6
    custom = get_json("/api/kelas", {"bobot": "custom", "w_C4": 10})
    default = get_json("/api/kelas")
    assert [s["id"] for s in custom["students"]] != [s["id"] for s in default["students"]]


def test_student_detail():
    d = get_json("/api/siswa/DUMMY-04")
    assert d["level"] == "tinggi" and d["referral"] and d["rank"] == 1
    assert len(d["factors"]) == 3 and d["actions"][0]["key"] == "referral"
    assert d["compare"]["points"] and len(d["compare"]["points"]) == 12
    crit = {c["code"]: c for c in d["criteria"]}
    assert len(crit) == 8 and crit["C4"]["concern"] == 1.0 and crit["C4"]["worse"]   # least sleep in the class
    assert crit["C3"]["label"] == "Perkiraan tingkat kecemasan"
    assert d["sensitivity"]["total"] == 32 and len(d["sensitivity"]["criteria"]) == 8
    assert call("GET", "/api/siswa/NOPE")["status"] == 404


def test_check_one_student():
    body = {"age": 17, "gender": "Female", "study_hours_per_day": 9, "exam_pressure": 9, "academic_performance": 58,
            "stress_level": 9, "sleep_hours": 4.5, "physical_activity": 0.5, "financial_stress": 8,
            "family_expectation": 9, "burnout_score": 8}
    st = webapp.state()
    settings = analysis.Settings({}, st)
    d = analysis.check_student(st, settings, body)
    assert d["level"] == "tinggi" and d["referral"] and d["n"] == 20001
    assert d["compare"]["points"] is None and len(d["compare"]["bins"]) == 20
    bad = analysis.check_student(st, settings, {**body, "sleep_hours": 40})
    assert "Jam tidur" in bad["errors"][0]


def test_export_flagged_only():
    r = call("GET", "/ekspor.csv")
    lines = r["body"].decode("utf-8-sig").strip().splitlines()
    assert r["status"] == 200 and lines[0].startswith("peringkat,id_siswa,prioritas")
    assert len(lines) - 1 == 3        # demo: 3 Tinggi, both referrals are among them


@pytest.fixture(scope="module")
def public_bundle(tmp_path_factory):
    path = tmp_path_factory.mktemp("analysis_bundle")
    bundle(path)
    with ZipFile(path / "analysis.zip") as archive:
        archive.extractall(path)
    return path


@pytest.fixture
def session(monkeypatch, public_bundle):
    monkeypatch.setattr(browser, "ROOT", public_bundle)
    return browser.BrowserSession()


def test_browser_model_parity(session):
    native = webapp.state()
    np.testing.assert_allclose(session.reference_pred, native.reference_pred, atol=1e-12, rtol=0)
    actual = analysis.class_list(session, analysis.Settings({}, session))
    expected = get_json("/api/kelas")
    assert actual["summary"] == expected["summary"]
    assert [{k: v for k, v in row.items() if k != "score"} for row in actual["students"]] == [
        {k: v for k, v in row.items() if k != "score"} for row in expected["students"]
    ]
    assert [row["score"] for row in actual["students"]] == pytest.approx([
        row["score"] for row in expected["students"]
    ])
    answers = {q.key: (q.low + q.high) / 2 if q.kind == "number" else 1
               for q in screening.QUESTIONS.values()}
    assessment = json.loads(session.dispatch("screen", json.dumps({"answers": answers})))
    expected_assessment = analysis.assess_screening(native, analysis.Settings({}, native), answers)
    assert assessment["score"] == pytest.approx(expected_assessment["score"])
    assert assessment["referral"] == expected_assessment["referral"]


def test_browser_import_is_local_then_rank(session):
    d = session.import_class(SAMPLE_EXPORT_PATH.read_bytes(), "kelas_xi.csv")
    assert d["n"] == 250 and d["name"] == "kelas_xi"
    settings = {"src": d["src"]}
    listing = json.loads(session.dispatch("class", json.dumps({"settings": settings})))
    assert listing["source"]["name"] == "kelas_xi" and listing["summary"]["n"] == 250
    assert listing["batch_eval"]["n"] == 250 and listing["batch_eval"]["spearman"] > 0.5
    exported = json.loads(session.dispatch("export", json.dumps({"settings": settings})))
    assert exported.startswith("\ufeffperingkat,id_siswa,prioritas")
    assert {s["key"] for s in get_json("/api/meta")["sources"]} == {"demo", "ref"}
    assert get_json("/api/kelas", settings)["source"]["key"] == "demo"


@pytest.mark.parametrize("path", ["/api/unggah", "/api/cek", "/api/skrining"])
def test_server_rejects_student_data(path):
    assert call("POST", path, body=b"{}")["status"] in {404, 405}


def test_method_page():
    redirect = call("GET", "/cara-perhitungan")
    assert redirect["status"] == 301 and redirect["headers"]["location"] == "/metode"
    r = call("GET", "/metode")
    html = r["body"].decode()
    assert r["status"] == 200 and "TOPSIS" in html and "Validasi" in html
    for heading in ("Perbandingan algoritma", "Sensitivitas", "Pemeriksaan keadilan per gender"):
        assert heading in html
