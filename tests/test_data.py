import io

import pandas as pd
import pytest

from spk.criteria import FEATURE_KEYS, TARGET
from spk.data import questionnaire
from spk.data.repository import SAMPLE_EXPORT_PATH, QuestionnaireRepository, TableRepository, from_upload
from spk.data.schema import validate


def test_synthetic_reference(synthetic):
    assert len(synthetic.frame) == 20000 and not synthetic.is_dummy
    assert list(synthetic.frame.columns[:11]) == list(FEATURE_KEYS)
    assert synthetic.has_measured_anxiety


def test_demo_class_is_labelled_dummy(demo):
    assert demo.is_dummy and len(demo.frame) == 12
    assert demo.frame.index.str.startswith("DUMMY-").all()
    assert demo.frame["source"].str.startswith("DUMMY").all()


def row(**changes):
    base = {"student_id": "x1", "age": 16, "gender": "Perempuan", "study_hours_per_day": 3,
            "exam_pressure": 5, "academic_performance": 80, "stress_level": 4, "sleep_hours": 7,
            "physical_activity": 2, "financial_stress": 3, "family_expectation": 6, "burnout_score": 2}
    return {**base, **changes}


def test_validate_cleans_and_reports():
    raw = pd.DataFrame([row(), row(student_id="x2", sleep_hours=30), row(student_id="x3", gender="?")])
    clean, report = validate(raw)
    assert clean.index.tolist() == ["x1"]
    assert clean.loc["x1", "gender"] == "Female"
    assert report["dropped_ids"] == ["x2", "x3"]
    assert report["invalid"] == {"gender": 1, "sleep_hours": 1}


def test_validate_requires_columns_and_unique_ids():
    with pytest.raises(ValueError, match="kolom tidak ditemukan"):
        validate(pd.DataFrame([{"age": 16}]))
    with pytest.raises(ValueError, match="ganda"):
        validate(pd.DataFrame([row(), row()]))


def test_validate_creates_ids_when_absent():
    raw = pd.DataFrame([row(), row()]).drop(columns="student_id")
    clean, _ = validate(raw)
    assert clean.index.tolist() == ["S0001", "S0002"]


def test_table_repository_reads_excel(tmp_path):
    path = tmp_path / "kelas.xlsx"
    pd.DataFrame([row(), row(student_id="x2")]).to_excel(path, index=False)
    data = TableRepository(path, "kelas", "test").load()
    assert data.frame.index.tolist() == ["x1", "x2"]


def test_questionnaire_conversion_first_row():
    raw = questionnaire.read_export(SAMPLE_EXPORT_PATH)
    conv = questionnaire.convert(raw)
    first = conv.table.iloc[0]
    # answers in the first row of the synthetic export:
    # 3 jam 30 menit, sleep 8 jam, grade 95.7, exercise "1-2 hari", born 19/01/2010, answered 07/09/2026
    assert first["study_hours_per_day"] == pytest.approx(3.5)
    assert first["sleep_hours"] == 8
    assert first["academic_performance"] == pytest.approx(95.7)
    assert first["physical_activity"] == 1.5
    assert first["age"] == 16
    assert first["gender"] == "Male"
    # exam stress "Kadang-kadang" = 3 -> 1 + 2 * 9/4
    assert first["exam_pressure"] == pytest.approx(5.5)
    # pocket money "Sering" = 4 -> 10 * (5 - 4) / 4
    assert first["financial_stress"] == pytest.approx(2.5)
    # stress: many_tasks Sering 4/5, time_insufficient Jarang 2/4, late_tasks "Tidak pernah" 1/4, late_night "1 kali" 2/4
    assert first["stress_level"] == pytest.approx(10 * (3 / 4 + 1 / 3 + 0 + 1 / 3) / 4)
    # burnout: Setuju 4, Netral 3, Netral 3 (agree5)
    assert first["burnout_score"] == pytest.approx(10 * (3 / 4 + 2 / 4 + 2 / 4) / 3)
    # anxiety: Sering 4, Kadang 3, focus Kadang 3 (reversed -> 2), Sering 4, Sering 4 -> (3+2+2+3+3)/2
    assert first[TARGET] == pytest.approx(6.5)


def test_questionnaire_dates_parse_mixed_formats_without_swapping_iso_month_and_day():
    raw = pd.Series(["2026-09-07 14:23:05.125000", "06/09/2026 13:04:05", "2026-09-08", "invalid"])
    parsed = questionnaire.parse_dates(raw, dayfirst=True)
    assert parsed.iloc[:3].tolist() == [
        pd.Timestamp("2026-09-07 14:23:05.125000"),
        pd.Timestamp("2026-09-06 13:04:05"),
        pd.Timestamp("2026-09-08"),
    ]
    assert pd.isna(parsed.iloc[3])


def test_excel_import_accepts_above_five_answers_and_counts_birthday():
    raw = questionnaire.read_export(SAMPLE_EXPORT_PATH).iloc[[0]].copy()
    mapping = questionnaire.load_mapping()
    columns, _ = questionnaire.find_columns(list(raw.columns), mapping)
    raw[columns["timestamp"]] = pd.Timestamp("2026-09-07 14:23:05.125000")
    raw[columns["birth_date"]] = pd.Timestamp("2012-09-07")
    raw[columns["late_night"]] = ">5 kali"
    raw[columns["late_tasks"]] = "> 5"
    workbook = io.BytesIO()
    raw.to_excel(workbook, index=False)

    imported = from_upload(workbook.getvalue(), "example.xlsx")
    record = imported.frame.iloc[0]
    assert record["age"] == 14
    assert record["stress_level"] == pytest.approx(10 * (3 / 4 + 1 / 3 + 1 + 1) / 4)
    assert imported.report["unparsed_answers"] == {}


def test_invalid_supplied_timestamp_does_not_use_today_for_age():
    raw = questionnaire.read_export(SAMPLE_EXPORT_PATH).iloc[[0]].copy()
    columns, _ = questionnaire.find_columns(list(raw.columns), questionnaire.load_mapping())
    raw[columns["timestamp"]] = "invalid"
    today = pd.Timestamp("2026-09-07")
    converted = questionnaire.convert(raw, today=today)
    assert pd.isna(converted.table.iloc[0]["age"])
    assert converted.report["unparsed_answers"]["timestamp"]["count"] == 1

    raw[columns["timestamp"]] = ""
    assert questionnaire.convert(raw, today=today).table.iloc[0]["age"] == 16


def test_questionnaire_output_has_no_personal_data():
    data = QuestionnaireRepository(SAMPLE_EXPORT_PATH).load()
    assert len(data.frame) > 200
    allowed = set(FEATURE_KEYS) | {TARGET}
    assert set(data.frame.columns) <= allowed
    assert "Nama Sekolah" in data.report["columns_ignored"]
    assert data.frame.index.str.startswith("R").all()


def test_questionnaire_missing_column_is_explained():
    raw = questionnaire.read_export(SAMPLE_EXPORT_PATH).drop(columns=["Jenis Kelamin"])
    with pytest.raises(ValueError, match="gender"):
        questionnaire.convert(raw)


def test_upload_detects_both_formats():
    table = pd.DataFrame([row(), row(student_id="x2")]).to_csv(index=False).encode()
    assert from_upload(table, "kelas.csv").frame.index.tolist() == ["x1", "x2"]
    export = SAMPLE_EXPORT_PATH.read_bytes()
    assert from_upload(export, "export.csv").frame.index[0] == "R0001"
    with pytest.raises(ValueError, match="csv atau .xlsx"):
        from_upload(b"x", "kelas.txt")


def test_questionnaire_quality_and_reliability():
    raw = questionnaire.read_export(SAMPLE_EXPORT_PATH)
    conv = questionnaire.convert(raw)
    assert conv.report["straight_lining_rows"] == 0
    rel = conv.report["reliability"]
    assert set(rel) >= {"stress_level", "burnout_score", TARGET}
    assert rel[TARGET]["alpha"] > 0.7

    # Force a straight-lining row where every scale column gets its first option (code 1).
    mapping = questionnaire.load_mapping()
    tweaked = raw.iloc[[0]].copy()
    for item, header in conv.report["columns_used"].items():
        spec = mapping["items"][item]
        if spec["kind"] == "scale":
            tweaked[header] = mapping["scales"][spec["scale"]][0]
    assert questionnaire.convert(tweaked).report["straight_lining_rows"] == 1
