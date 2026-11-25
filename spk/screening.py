"""Quick screening: the 17 questionnaire items a counsellor answers about one student.

The answers use the questionnaire's own scales (questionnaire_mapping.json), so a counsellor can copy
them straight from a student's Google Form, and they are turned into the 11 features by the same
`questionnaire.derive()` that converts a whole export. The five psychological items are left out on
purpose: the screening estimates anxiety without asking about symptoms.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from .criteria import FEATURE_KEYS
from .data import questionnaire

MAPPING = questionnaire.load_mapping()
SCALES = MAPPING["scales"]
VALUE_MAPS = MAPPING["value_maps"]


@dataclass(frozen=True)
class Question:
    key: str
    label: str
    kind: str                       # "number" or "choice"
    options: tuple[str, ...] = ()   # choice: answer labels, coded 1..n in this order
    low: float | None = None
    high: float | None = None
    unit: str = ""
    error: str = ""


@dataclass(frozen=True)
class Step:
    key: str
    title: str
    questions: tuple[Question, ...] = field(default_factory=tuple)


def _choice(key, label, scale, error):
    return Question(key, label, "choice", tuple(SCALES[scale]), error=error)


EXERCISE = tuple(VALUE_MAPS["exercise_days"])
GENDER = ("Perempuan", "Laki-laki")

STEPS: tuple[Step, ...] = (
    Step("siswa", "Siswa", (
        Question("age", "Usia siswa", "number", low=12, high=21, unit="tahun",
                 error="Tulis usia siswa dalam tahun, antara 12 dan 21."),
        Question("gender", "Jenis kelamin", "choice", GENDER, error="Pilih jenis kelamin siswa."),
        Question("report_grade", "Nilai rata-rata rapor terakhir", "number", low=0, high=100,
                 error="Tulis nilai rapor sebagai angka antara 0 dan 100."),
    )),
    Step("belajar", "Belajar", (
        Question("study_hours", "Jam belajar per hari di luar sekolah", "number", low=0, high=14, unit="jam",
                 error="Tulis jam belajar per hari, antara 0 dan 14."),
        _choice("late_night", "Belajar sampai larut malam, dalam seminggu", "late_night4",
                "Pilih seberapa sering siswa belajar sampai larut malam."),
        _choice("time_insufficient", "Merasa waktu belajar tidak cukup", "insufficient4",
                "Pilih seberapa sering waktu belajarnya terasa kurang."),
        _choice("late_tasks", "Tugas yang terlambat dikumpulkan", "late_tasks4",
                "Pilih jumlah tugas yang terlambat."),
    )),
    Step("tidur", "Tidur dan aktivitas", (
        Question("sleep_duration", "Jam tidur per malam", "number", low=3, high=12, unit="jam",
                 error="Tulis jam tidur per malam, antara 3 dan 12."),
        Question("exercise_days", "Hari berolahraga minimal 20 menit, seminggu terakhir", "choice", EXERCISE,
                 error="Pilih berapa hari siswa berolahraga."),
        _choice("pocket_money", "Uang saku cukup untuk kebutuhan di sekolah", "jajan5",
                "Pilih seberapa sering uang sakunya cukup."),
    )),
    Step("tekanan", "Tekanan", (
        _choice("many_tasks", "Merasa punya terlalu banyak tugas sekaligus", "freq5",
                "Pilih seberapa sering tugasnya menumpuk."),
        _choice("exam_stress", "Merasa tertekan karena ujian atau nilai", "freq5",
                "Pilih seberapa sering ujian menekan siswa."),
        _choice("fear_parents", "Takut mengecewakan orang tua soal prestasi", "freq5",
                "Pilih seberapa sering siswa takut mengecewakan orang tua."),
        _choice("family_demand", "Keluarga menuntut nilai yang sangat tinggi", "freq5",
                "Pilih seberapa sering keluarga menuntut nilai tinggi."),
    )),
    Step("lelah", "Kelelahan", (
        _choice("time_split", "Sulit membagi waktu sekolah dan belajar", "agree5",
                "Pilih seberapa setuju siswa sulit membagi waktu."),
        _choice("exhausted", "Lelah karena banyak kegiatan sekolah", "agree5",
                "Pilih seberapa setuju siswa kelelahan."),
        _choice("lost_interest", "Kehilangan minat dan motivasi belajar", "agree5",
                "Pilih seberapa setuju siswa kehilangan minat."),
    )),
)

QUESTIONS: dict[str, Question] = {q.key: q for s in STEPS for q in s.questions}


def questions_payload() -> list[dict]:
    return [{"key": s.key, "title": s.title,
             "questions": [{"key": q.key, "label": q.label, "kind": q.kind, "options": list(q.options),
                            "low": q.low, "high": q.high, "unit": q.unit, "error": q.error}
                           for q in s.questions]}
            for s in STEPS]


def parse_answers(answers: dict) -> tuple[dict[str, float | str], dict[str, str]]:
    """Answers as sent by the form -> (item values, errors by key). Choices arrive as their 1-based code."""
    items: dict[str, float | str] = {}
    errors: dict[str, str] = {}
    for q in QUESTIONS.values():
        raw = answers.get(q.key)
        try:
            if q.kind == "number":
                v = float(str(raw).replace(",", "."))
                if not q.low <= v <= q.high:
                    raise ValueError
            else:
                v = int(raw)
                if not 1 <= v <= len(q.options):
                    raise ValueError
        except (TypeError, ValueError):
            errors[q.key] = q.error
            continue
        items[q.key] = v
    return items, errors


def features(items: dict[str, float | str], today: pd.Timestamp | None = None) -> dict[str, float | str]:
    """Item values -> the 11 model features, through questionnaire.derive()."""
    today = (today or pd.Timestamp.today()).normalize()
    row = {k: v for k, v in items.items() if k not in ("age", "gender", "exercise_days")}
    # the form asks the age; derive() wants a birth date: half a year past the birthday
    row["birth_date"] = today - pd.Timedelta(days=round(items["age"] * 365.25 + 182))
    row["timestamp"] = today
    row["gender"] = "Female" if items["gender"] == 1 else "Male"
    row["exercise_days"] = VALUE_MAPS["exercise_days"][EXERCISE[int(items["exercise_days"]) - 1]]
    frame = pd.DataFrame([row])
    for col in ("birth_date", "timestamp"):
        frame[col] = pd.to_datetime(frame[col])
    out = questionnaire.derive(frame, today=today).iloc[0]
    return {k: (out[k] if k == "gender" else float(out[k])) for k in FEATURE_KEYS}
