"""The only way the rest of the app gets student data.

    repo = reference_repository()        # configured by environment variables, see below
    data = repo.load()                   # -> StudentData (validated student table + description)

Implementations:
    TableRepository           a CSV/Excel file already in the student-table format (schema.py)
    QuestionnaireRepository   a raw Google Form export, converted by questionnaire.py
    + the two built-in sets: synthetic_repository() and demo_repository()

Switching to real data means pointing SPK_REFERENCE_KIND / SPK_REFERENCE_PATH at the new file.
A database version only needs a class with the same load() method.
"""
from __future__ import annotations

import io
import os
from pathlib import Path
from typing import Protocol

import pandas as pd

from . import questionnaire
from .schema import StudentData, validate

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
SYNTHETIC_PATH = DATA_DIR / "synthetic" / "students_synthetic.csv"
DEMO_PATH = DATA_DIR / "demo" / "demo_class_DUMMY.csv"
SAMPLE_EXPORT_PATH = DATA_DIR / "questionnaire" / "sample_export_SYNTHETIC.csv"
MAX_UPLOAD_BYTES = 5 * 1024 * 1024


class StudentRepository(Protocol):
    def load(self) -> StudentData: ...


def read_table(source, filename: str | None = None) -> pd.DataFrame:
    name = (filename or str(source)).lower()
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(source)
    return pd.read_csv(source)


class TableRepository:
    """A file in the student-table format."""

    def __init__(self, path: Path | str, name: str, description: str, is_dummy: bool = False):
        self.path, self.name, self.description, self.is_dummy = Path(path), name, description, is_dummy

    def load(self) -> StudentData:
        frame, report = validate(read_table(self.path))
        return StudentData(frame, self.name, self.description, self.is_dummy, report)


class QuestionnaireRepository:
    """A raw Google Form export (CSV/Excel), converted with spk/data/questionnaire_mapping.json."""

    def __init__(self, path: Path | str, name: str = "Kuesioner", description: str = "",
                 is_dummy: bool = False, mapping_path: Path | str | None = None):
        self.path, self.name, self.is_dummy = Path(path), name, is_dummy
        self.description = description or f"Ekspor kuesioner: {self.path.name}"
        self.mapping_path = mapping_path

    def load(self) -> StudentData:
        mapping = questionnaire.load_mapping(self.mapping_path) if self.mapping_path else None
        conv = questionnaire.convert(questionnaire.read_export(self.path), mapping)
        frame, report = validate(conv.table, id_prefix="R")
        return StudentData(frame, self.name, self.description, self.is_dummy, {**conv.report, **report})


def synthetic_repository() -> TableRepository:
    return TableRepository(
        SYNTHETIC_PATH, "Data sintetis 20.000 siswa",
        "Sampel 2% dataset Kaggle 'Student Mental Health and Burnout' (data sintetis). "
        "Dipakai sebagai populasi referensi sampai data kuesioner riil tersedia.")


def demo_repository() -> TableRepository:
    return TableRepository(
        DEMO_PATH, "Kelas contoh",
        "DATA DUMMY: 12 siswa yang diambil dari data sintetis dengan seed tetap (scripts/make_demo_class.py). "
        "Bukan data siswa sungguhan.", is_dummy=True)


def reference_repository() -> StudentRepository:
    """The population the model trains on and single students are compared against.

    SPK_REFERENCE_KIND = synthetic (default) | table | questionnaire
    SPK_REFERENCE_PATH = path to the file for 'table' or 'questionnaire'
    """
    kind = os.environ.get("SPK_REFERENCE_KIND", "synthetic").strip().lower()
    path = os.environ.get("SPK_REFERENCE_PATH", "").strip()
    if kind == "synthetic":
        return synthetic_repository()
    if not path:
        raise ValueError(f"SPK_REFERENCE_KIND={kind} needs SPK_REFERENCE_PATH")
    if kind == "table":
        return TableRepository(path, Path(path).name, f"Tabel siswa: {path}")
    if kind == "questionnaire":
        return QuestionnaireRepository(path, f"Kuesioner ({Path(path).name})")
    raise ValueError(f"unknown SPK_REFERENCE_KIND {kind!r}; use synthetic, table or questionnaire")


def from_upload(content: bytes, filename: str) -> StudentData:
    """An uploaded file: a student table or a questionnaire export, detected by its columns."""
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValueError(f"berkas lebih besar dari {MAX_UPLOAD_BYTES // (1024 * 1024)} MB")
    if not filename.lower().endswith((".csv", ".xlsx", ".xls")):
        raise ValueError("unggah berkas .csv atau .xlsx")
    raw = read_table(io.BytesIO(content), filename)
    if questionnaire.looks_like_export(raw):
        conv = questionnaire.convert(questionnaire.read_export(io.BytesIO(content), filename))
        frame, report = validate(conv.table, id_prefix="R")
        return StudentData(frame, Path(filename).stem, "Ekspor kuesioner yang diunggah",
                           report={**conv.report, **report})
    frame, report = validate(raw)
    return StudentData(frame, Path(filename).stem, "Tabel siswa yang diunggah", report=report)
