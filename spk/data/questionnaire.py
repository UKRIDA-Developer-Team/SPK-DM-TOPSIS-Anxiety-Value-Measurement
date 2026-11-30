"""Google Form export -> student table (the format in schema.py).

    raw export --find columns--> one column per item --parse answers--> numbers
               --derive--> the 11 features (+ measured anxiety)

Only derived numbers leave this module. Names, e-mails, schools and every other column of the
export are never copied, so the student table holds no personal data.
The formulas in derive() are documented in docs/questionnaire-format.md.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from ..criteria import FEATURE_KEYS, TARGET

MAPPING_PATH = Path(__file__).with_name("questionnaire_mapping.json")
DUP_SUFFIX = re.compile(r"\.\d+$")          # pandas renames a repeated header "X" to "X.1"
LIST_NUMBER = re.compile(r"^\d{1,2}\.\s*(?=\S)")
ANXIETY_ITEMS = ["p1_nervous", "p2_worry", "p3_focus", "p4_distracted", "p5_hard_finish"]
REVERSED_ITEMS = {"p3_focus"}   # "how often can you concentrate": more often = less anxious
COMPOSITES = {
    "stress_level": ["many_tasks", "time_insufficient", "late_tasks", "late_night"],
    "family_expectation": ["fear_parents", "family_demand"],
    "burnout_score": ["time_split", "exhausted", "lost_interest"],
    TARGET: ANXIETY_ITEMS,
}


def load_mapping(path: Path | str = MAPPING_PATH) -> dict:
    return json.loads(Path(path).read_text())


def norm(text) -> str:
    s = str(text).replace(" ", " ").replace("–", "-").replace("—", "-")
    s = re.sub(r"\s*-\s*", "-", s)
    s = re.sub(r"([<>])\s+(?=\d)", r"\1", s)
    return re.sub(r"\s+", " ", s).strip().lower()


# ---------- finding columns ----------

def find_columns(headers: list[str], mapping: dict) -> tuple[dict[str, str], list[str]]:
    """item -> header. Returns (found, missing required items)."""
    plain = [(h, norm(DUP_SUFFIX.sub("", h))) for h in headers]
    found: dict[str, str] = {}
    missing: list[str] = []
    for item, spec in mapping["items"].items():
        for rule in spec["find"]:
            hits = [h for h, n in plain if norm(rule["contains"]) in n]
            k = rule.get("occurrence", 1)
            if len(hits) >= k:
                found[item] = hits[k - 1]
                break
        else:
            if not spec.get("optional"):
                missing.append(item)
    return found, missing


# ---------- parsing answers ----------

def parse_hours(value) -> float:
    """'Dibawah 30 menit' -> 0.25, '1 jam 30 menit' -> 1.5, '7' -> 7.0, '7,5' -> 7.5."""
    if pd.isna(value):
        return np.nan
    s = LIST_NUMBER.sub("", norm(value))
    if "dibawah" in s or "di bawah" in s or s.startswith("<"):
        return 0.25
    h = re.search(r"(\d+(?:[.,]\d+)?)\s*jam", s)
    m = re.search(r"(\d+)\s*menit", s)
    if h or m:
        return (float(h.group(1).replace(",", ".")) if h else 0.0) + (int(m.group(1)) / 60 if m else 0.0)
    try:
        return float(s.replace(",", "."))
    except ValueError:
        return np.nan


def parse_number(value) -> float:
    if pd.isna(value):
        return np.nan
    m = re.search(r"-?\d+(?:\.\d+)?", norm(value).replace(",", "."))
    return float(m.group(0)) if m else np.nan


def scale_codes(options: list[str]) -> dict[str, int]:
    """Ordered answer options -> {answer: 1..n}. Bare digits are accepted unless an option is a digit."""
    table = {norm(o): i + 1 for i, o in enumerate(options)}
    if not any(norm(o).isdigit() for o in options):
        table.update({str(i + 1): i + 1 for i in range(len(options))})
    return table


def lookup(value, table: dict):
    if pd.isna(value):
        return np.nan
    s = norm(value)
    return table.get(s, table.get(LIST_NUMBER.sub("", s), np.nan))


def parse_dates(series: pd.Series, dayfirst: bool) -> pd.Series:
    """Read year-first Excel dates and locale-formatted exports in the same column."""
    values = series.astype("string").str.strip()
    iso = values.str.match(r"\d{4}-\d{2}-\d{2}(?:\b|T)", na=False)
    year_first = pd.to_datetime(values.where(iso), format="ISO8601", errors="coerce")
    local = pd.to_datetime(values.where(~iso), format="mixed", dayfirst=dayfirst, errors="coerce")
    return year_first.where(iso, local)


def parse(series: pd.Series, spec: dict, mapping: dict) -> pd.Series:
    kind = spec["kind"]
    if kind == "hours":
        out = series.map(parse_hours)
    elif kind == "number":
        out = series.map(parse_number)
    elif kind == "scale":
        scale = spec["scale"]
        table = scale_codes(mapping["scales"][scale])
        for alias, option in mapping.get("scale_aliases", {}).get(scale, {}).items():
            table[norm(alias)] = table[norm(option)]
        out = series.map(lambda v: lookup(v, table))
    elif kind == "map":
        table = {norm(k): v for k, v in mapping["value_maps"][spec["map"]].items()}
        out = series.map(lambda v: lookup(v, table))
    elif kind in ("date", "datetime"):
        return parse_dates(series, dayfirst=mapping.get("date_dayfirst", True))
    else:
        raise ValueError(f"unknown item kind {kind!r}")
    if "range" in spec:
        lo, hi = spec["range"]
        out = out.where(out.between(lo, hi))
    return out


# ---------- deriving features ----------

def unit(codes: pd.Series, levels: int) -> pd.Series:
    """Answer code 1..levels -> 0..1."""
    return (codes - 1) / (levels - 1)


def mean_unit(items: pd.DataFrame, levels: dict[str, int]) -> pd.Series:
    """Mean of several items on 0..1; NaN if any item is missing."""
    return pd.concat([unit(items[c], n) for c, n in levels.items()], axis=1).mean(axis=1, skipna=False)


def derive(items: pd.DataFrame, today: pd.Timestamp | None = None) -> pd.DataFrame:
    """Parsed items -> the 11 features on the synthetic data's scales (+ measured anxiety)."""
    out = pd.DataFrame(index=items.index)
    answered = items["timestamp"] if "timestamp" in items else pd.Series(pd.NaT, index=items.index)
    answered = answered.fillna(today or pd.Timestamp.today().normalize())
    birthday = items["birth_date"].dt
    answer_month, answer_day = answered.dt.month, answered.dt.day
    birthday_pending = answer_month.lt(birthday.month) | (
        answer_month.eq(birthday.month) & answer_day.lt(birthday.day)
    )
    out["age"] = answered.dt.year - birthday.year - birthday_pending.astype(int)
    out["gender"] = items["gender"]
    out["study_hours_per_day"] = items["study_hours"]
    out["exam_pressure"] = 1 + (items["exam_stress"] - 1) * 9 / 4                          # 1-5 -> 1-10
    out["academic_performance"] = items["report_grade"]
    out["stress_level"] = 10 * mean_unit(items, {"many_tasks": 5, "time_insufficient": 4,
                                                 "late_tasks": 4, "late_night": 4})         # 0-10
    out["sleep_hours"] = items["sleep_duration"]
    out["physical_activity"] = items["exercise_days"]
    out["financial_stress"] = 10 * (5 - items["pocket_money"]) / 4                          # reversed
    out["family_expectation"] = 10 * mean_unit(items, {"fear_parents": 5, "family_demand": 5})
    out["burnout_score"] = 10 * mean_unit(items, {"time_split": 5, "exhausted": 5, "lost_interest": 5})
    out = out[list(FEATURE_KEYS)]
    if all(c in items for c in ANXIETY_ITEMS):
        parts = [(5 - items[c]) if c in REVERSED_ITEMS else (items[c] - 1) for c in ANXIETY_ITEMS]
        out[TARGET] = pd.concat(parts, axis=1).sum(axis=1, min_count=len(parts)) / 2         # 0-20 -> 0-10
    return out


def cronbach_alpha(frame: pd.DataFrame) -> dict[str, float | int | None]:
    """Internal consistency (Cronbach's alpha) across complete rows for one composite."""
    full = frame.dropna()
    k, n = full.shape[1], len(full)
    total = float(full.sum(axis=1).var(ddof=1)) if n >= 3 else 0.0
    alpha = (k / (k - 1)) * (1.0 - float(full.var(ddof=1).sum()) / total) if k >= 2 and total > 0 else None
    return {"alpha": None if alpha is None else round(float(alpha), 3), "items": int(k), "n": int(n)}


def reliability(items: pd.DataFrame, mapping: dict) -> dict[str, dict]:
    """Cronbach's alpha per multi-item composite present in `items`."""
    out = {}
    for name, cols in COMPOSITES.items():
        present = [c for c in cols if c in items]
        if len(present) < 2:
            continue
        units = {}
        for c in present:
            levels = len(mapping["scales"][mapping["items"][c]["scale"]])
            u = unit(items[c], levels)
            units[c] = (1.0 - u) if c in REVERSED_ITEMS else u
        out[name] = cronbach_alpha(pd.DataFrame(units, index=items.index))
    return out


def straight_lining_count(items: pd.DataFrame, mapping: dict) -> int:
    """Rows where every answered Likert scale item has the exact same numeric code."""
    scale_cols = [c for c, spec in mapping["items"].items() if spec["kind"] == "scale" and c in items]
    if len(scale_cols) < 3:
        return 0
    sub = items[scale_cols]
    answered = sub.notna().sum(axis=1) >= 3
    return int((answered & (sub.nunique(axis=1) == 1)).sum())


@dataclass
class Conversion:
    table: pd.DataFrame     # student table (before schema validation), no personal data
    report: dict


def read_export(path_or_buffer, filename: str | None = None) -> pd.DataFrame:
    name = (filename or str(getattr(path_or_buffer, "name", path_or_buffer))).lower()
    if name.endswith((".xlsx", ".xls")):
        return pd.read_excel(path_or_buffer, dtype=str)
    return pd.read_csv(path_or_buffer, dtype=str)


def looks_like_export(df: pd.DataFrame, mapping: dict | None = None) -> bool:
    found, _ = find_columns(list(map(str, df.columns)), mapping or load_mapping())
    return len(found) >= 10


def convert(raw: pd.DataFrame, mapping: dict | None = None, today: pd.Timestamp | None = None) -> Conversion:
    mapping = mapping or load_mapping()
    raw = raw.copy()
    raw.columns = [str(c) for c in raw.columns]
    found, missing = find_columns(list(raw.columns), mapping)
    if missing:
        raise ValueError(f"pertanyaan kuesioner tidak ditemukan untuk: {', '.join(missing)}. "
                         "Sesuaikan 'contains' di spk/data/questionnaire_mapping.json.")
    items = pd.DataFrame({item: parse(raw[header], mapping["items"][item], mapping)
                          for item, header in found.items()}, index=raw.index)

    table = derive(items, today)
    unparsed = {}
    for item, header in found.items():
        given = raw[header].notna() & (raw[header].astype(str).str.strip() != "")
        invalid = given & items[item].isna()
        bad = raw.loc[invalid, header]
        if len(bad):
            unparsed[item] = {"count": int(len(bad)), "examples": sorted(map(str, bad.unique()))[:3]}
        if item == "timestamp":
            # An absent timestamp may use today's date. An invalid supplied date cannot determine age.
            table.loc[invalid, "age"] = np.nan

    answers = [found[i] for i in found if i != "timestamp"]
    duplicate = raw[answers].duplicated()
    table = table[~duplicate].reset_index(drop=True)
    table.insert(0, "student_id", [f"R{i + 1:04d}" for i in range(len(table))])
    report = {"rows_raw": int(len(raw)), "duplicates_removed": int(duplicate.sum()),
              "straight_lining_rows": straight_lining_count(items, mapping),
              "reliability": reliability(items, mapping),
              "columns_used": found, "columns_ignored": [h for h in raw.columns if h not in found.values()],
              "unparsed_answers": unparsed}
    return Conversion(table, report)
