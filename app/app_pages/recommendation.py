"""Core feature: questionnaire/feature input -> RF prediction -> TOPSIS Ci + label rule, with explanations."""
import pandas as pd
import streamlit as st

import ui
from spk import config, data, explain, gform, i18n, model, recommend
from spk import plots

L = ui.lang()
MAPPING = gform.load_mapping()
SCALES = MAPPING["scales"]

st.title("🔮 " + ui.T("reco_title"))
st.write(ui.T("reco_intro"))

tab_one, tab_many = st.tabs([ui.T("tab_single"), ui.T("tab_batch")])


def stable_radio(label, options, state, fmt, **kw):
    """Radio whose choice survives a language switch.

    Widgets with a format_func lose their selection when the labels change, so the
    widget key includes the language and the choice itself lives in `state`.
    """
    current = st.session_state.get(state)
    if current not in options:
        current = options[0]
    value = st.radio(label, options, index=options.index(current), key=f"{state}_{L}", format_func=fmt, **kw)
    st.session_state[state] = value
    return value


# ---------------------------------------------------------------- one student
def scale_input(field: str, scale: str, default: int, container=st):
    options = SCALES[scale]
    return container.select_slider(
        i18n.question(field, L), options=list(range(1, len(options) + 1)), value=default,
        format_func=lambda i: i18n.option_label(scale, i - 1, options[i - 1], L), key=f"q_{field}_{L}")


def questionnaire_form():
    hours = [0.25, 0.5] + [x / 2 for x in range(2, 24)]
    sleep = [x / 2 for x in range(8, 25)]
    days = MAPPING["value_maps"]["exercise_days"]
    with st.form("questionnaire"):
        st.markdown(f"**{ui.T('sec_q_identity')}**")
        c1, c2 = st.columns(2)
        gender = c1.radio(i18n.question("gender", L), ["Male", "Female"], horizontal=True, key=f"q_gender_{L}",
                          format_func=lambda g: {"Male": "Laki-laki", "Female": "Perempuan"}[g] if L == "id" else g)
        age = c2.number_input(ui.T("age_q"), 12, 30, 16, key=f"q_age_{L}")

        st.markdown(f"**{ui.T('sec_q_study')}**")
        c1, c2 = st.columns(2)
        f = {"gender": gender, "age": age}
        f["study_hours"] = c1.select_slider(i18n.question("study_hours", L), hours, value=2.0, key=f"q_study_{L}",
                                            format_func=lambda h: i18n.hours_label(h, L))
        f["report_grade"] = c2.number_input(i18n.question("report_grade", L), 0.0, 100.0, 82.0, 0.5, key=f"q_grade_{L}")
        f["late_night"] = scale_input("late_night", "late_night4", 2, c1)
        f["time_insufficient"] = scale_input("time_insufficient", "insufficient4", 2, c2)
        f["late_tasks"] = scale_input("late_tasks", "late_tasks4", 1, c1)

        st.markdown(f"**{ui.T('sec_q_pressure')}**")
        c1, c2 = st.columns(2)
        f["many_tasks"] = scale_input("many_tasks", "freq5", 3, c1)
        f["exam_stress"] = scale_input("exam_stress", "freq5", 3, c2)
        f["fear_parents"] = scale_input("fear_parents", "freq5", 3, c1)
        f["family_demand"] = scale_input("family_demand", "freq5", 3, c2)

        st.markdown(f"**{ui.T('sec_q_life')}**")
        c1, c2 = st.columns(2)
        f["sleep_duration"] = c1.select_slider(i18n.question("sleep_duration", L), sleep, value=7.0, key=f"q_sleep_{L}",
                                               format_func=lambda h: i18n.hours_label(h, L))
        day_labels = list(days)
        pick = c2.select_slider(i18n.question("exercise_days", L), list(range(len(day_labels))), value=1,
                                key=f"q_days_{L}",
                                format_func=lambda i: i18n.option_label("exercise_days", i, day_labels[i], L))
        f["exercise_days"] = days[day_labels[pick]]
        f["pocket_money"] = scale_input("pocket_money", "jajan5", 4, c1)

        st.markdown(f"**{ui.T('sec_q_burnout')}**")
        c1, c2, c3 = st.columns(3)
        f["time_split"] = scale_input("time_split", "agree5", 3, c1)
        f["exhausted"] = scale_input("exhausted", "agree5", 3, c2)
        f["lost_interest"] = scale_input("lost_interest", "agree5", 2, c3)
        submitted = st.form_submit_button(ui.T("submit"), type="primary")
    if submitted:
        features = gform.derive(pd.DataFrame([f])).iloc[0][config.FEATURES].to_dict()
        st.session_state["assess_features"] = features


def advanced_form():
    with st.form("advanced"):
        cols = st.columns(3)
        values = {}
        lo, hi, default = config.INPUT_RANGES["age"]
        values["age"] = cols[0].number_input(i18n.feature("age", L), lo, hi, default, key="a_age")
        values["gender"] = cols[1].selectbox(i18n.feature("gender", L), list(config.GENDER_MAP), key="a_gender")
        numeric = [c for c in config.FEATURES if c not in ("age", "gender")]
        for i, feat in enumerate(numeric):
            lo, hi, default = config.INPUT_RANGES[feat]
            values[feat] = cols[(i + 2) % 3].slider(i18n.feature(feat, L), float(lo), float(hi), float(default), 0.1,
                                                   help=i18n.feature_help(feat, L), key=f"a_{feat}")
        if st.form_submit_button(ui.T("submit"), type="primary"):
            st.session_state["assess_features"] = values


def fmt_rule_value(test: str, v) -> str:
    if v is None:
        return "—"
    if isinstance(v, tuple):
        return " / ".join(f"{x:.2f}" for x in v)
    return f"{v:.3f}" if test == "ci_ge" else f"{v:.2f}"


def render_result(features: dict):
    rf, meta = ui.load_active()
    ref = ui.reference()
    a = recommend.assess(rf, meta, features, ui.profile_key())

    if a.safety:
        contact = config.REFERRAL_CONTACT[L]
        st.error(f"**{ui.T('safety_title')}** — " +
                 ui.T("safety_body", pct=100 - config.SAFETY_PERCENTILE, contact=contact), icon="🚨")

    m1, m2, m3 = st.columns(3)
    m1.metric(ui.T("res_pred"), f"{a.rf_score:.2f} / 10", help=ui.T("res_pred_help", p=a.rf_percentile))
    m2.metric(ui.T("res_priority"), f"{a.preference:.3f}", help=ui.T("res_priority_help", p=a.priority_percentile))
    m3.metric(ui.T("res_best"), i18n.alt(a.best, L), help=i18n.alt_desc(a.best, L))
    st.caption(f"**{i18n.alt(a.best, L)}** — {i18n.alt_desc(a.best, L)}")

    st.subheader(ui.T("res_rule"))
    st.caption(ui.T("res_rule_help"))
    trace = explain.rule_trace(a, ref)
    chosen = next(i for i, r in enumerate(trace) if r["met"])
    table = pd.DataFrame({
        ui.T("alternative"): [("→ " if i == chosen else "") + i18n.alt(r["alt"], L) for i, r in enumerate(trace)],
        ui.T("rule_col_check"): [ui.T(f"rule_{r['test']}") for r in trace],
        ui.T("rule_col_value"): [fmt_rule_value(r["test"], r["value"]) for r in trace],
        ui.T("rule_col_thr"): [fmt_rule_value(r["test"], r["threshold"]) for r in trace],
        ui.T("rule_col_met"): ["✅" if r["met"] else "—" for r in trace],
    })
    st.table(table.set_index(ui.T("alternative")).style.apply(
        lambda row: ["background-color: #d4edda" if row.name.startswith("→") else "" for _ in row], axis=1))
    if a.also:
        st.info(f"**{ui.T('res_also')}:** " + " · ".join(
            f"{i18n.alt(x, L)} — {i18n.alt_desc(x, L)}" for x in a.also))
    if a.safety and a.best != "Counseling":
        st.info(f"➕ {i18n.alt('Counseling', L)} — {i18n.alt_desc('Counseling', L)}")

    st.subheader(ui.T("res_why"))
    for line in explain.narrative(a, ui.profile_label(), L):
        st.markdown(f"- {line}")
    st.markdown(f"**{ui.T('res_dist')}**")
    st.caption(ui.T("res_dist_help"))
    ui.show(plots.position_bars(a.steps, L))

    with st.expander(ui.T("res_steps")):
        st.caption(ui.T("res_steps_help"))
        steps = a.steps.copy()
        steps.index = [i18n.feature(c, L) for c in steps.index]
        steps.insert(0, ui.T("type"), [config.CRITERIA_TYPE[c] for c in config.CRITERIA])
        steps = steps.rename(columns={"x": "x", "norm": "√Σx²", "r": "r", "w": "w", "v": "v",
                                      "a_plus": "A+", "a_minus": "A−", "sq_plus": "(v−A+)²",
                                      "sq_minus": "(v−A−)²", "position": ui.T("position")})
        fmt = {c: "{:.6f}" for c in ["r", "v", "A+", "A−"]} | {"(v−A+)²": "{:.2e}", "(v−A−)²": "{:.2e}",
                                                               "x": "{:.2f}", "√Σx²": "{:.1f}", "w": "{:.3f}",
                                                               ui.T("position"): "{:.2f}"}
        st.table(steps.style.format(fmt))
        st.markdown(
            f"D+ = √Σ(v−A+)² = **{a.d_plus:.6f}** · D− = √Σ(v−A−)² = **{a.d_minus:.6f}** · "
            f"Ci = D− / (D+ + D−) = **{a.preference:.4f}**")
        other = {i18n.feature(k, L): v for k, v in a.features.items() if k not in config.CRITERIA}
        st.caption(ui.T("res_inputs") + ": " + ", ".join(
            f"{k}: {v:.2f}" if isinstance(v, float) else f"{k}: {v}" for k, v in other.items()))

    with st.expander(ui.T("res_sens")):
        st.caption(ui.T("res_sens_help"))
        sens = a.sensitivity.copy()
        sens["cell"] = [f"{i18n.alt(lab, L)} ({p:.0f})" for lab, p in zip(sens["label"], sens["percentile"])]
        grid = sens.pivot(index="criterion", columns="delta", values="cell").reindex(config.CRITERIA)
        changed = sens.pivot(index="criterion", columns="delta", values="changed").reindex(config.CRITERIA)
        grid.index = [i18n.feature(c, L) for c in grid.index]
        grid.columns = [f"{d:+.0%}" for d in grid.columns]
        changed.index, changed.columns = grid.index, grid.columns
        st.table(grid.style.apply(lambda _: changed.map(
            lambda c: "background-color: #f8d7da" if c else "").to_numpy(), axis=None))
        k = int(sens["changed"].sum())
        if k == 0:
            st.success(ui.T("res_sens_stable", k=len(sens), n=len(sens),
                            lo=sens["percentile"].min(), hi=sens["percentile"].max()))
        else:
            crit = sens.loc[sens["changed"], "criterion"].value_counts().index[0]
            st.warning(ui.T("res_sens_changes", k=k, n=len(sens), crit=i18n.feature(crit, L)))


with tab_one:
    mode = stable_radio(ui.T("mode"), ["q", "adv"], "input_mode_choice",
                        lambda m: ui.T("mode_q" if m == "q" else "mode_adv"), horizontal=True, help=ui.T("mode_help"))
    ex = st.columns([2, 1, 1, 4])
    ex[0].markdown(f"<div style='padding-top:0.45rem'>{ui.T('examples')}</div>", unsafe_allow_html=True)
    for col, key in zip(ex[1:3], ("high", "low")):
        if col.button(ui.T(f"example_{key}"), key=f"example_{key}", width="stretch"):
            st.session_state["assess_features"] = dict(config.EXAMPLE_PROFILES[key])
    if mode == "q":
        questionnaire_form()
    else:
        advanced_form()
    if "assess_features" in st.session_state:
        st.divider()
        render_result(st.session_state["assess_features"])


# ---------------------------------------------------------------- many students
def load_batch(upload):
    """Returns (frame with FEATURES [+ target], info message) or raises ValueError with a user message."""
    if upload is None:
        choice = stable_radio(ui.T("batch_default"), ["kaggle", "gform"], "batch_demo_choice",
                              lambda k: ui.T(f"batch_demo_{k}"), horizontal=True)
        if choice == "kaggle":
            return ui.load_population()[config.FEATURES], None
        raw = gform.read_export(config.SAMPLE_GFORM_PATH)
    else:
        raw = gform.read_export(upload)

    if set(config.FEATURES) <= set(raw.columns):
        clean, issues = data.validate_values(raw)
        keep = config.FEATURES + ([config.TARGET] if config.TARGET in clean else [])
        if config.TARGET in keep:
            clean[config.TARGET] = pd.to_numeric(clean[config.TARGET], errors="coerce")
        ids = raw["student_id"] if "student_id" in raw else [f"STU{i + 1:05d}" for i in range(len(raw))]
        frame = clean[keep].set_axis(pd.Index(ids, name="student_id"))
        note = ui.T("batch_detected_csv", n=len(frame))
        problems = {k: v for k, v in issues.items() if v and k != "missing"}
        if problems:
            note += f" ⚠️ {problems}"
        return frame, note
    try:
        prepared = gform.prepare(raw)
    except ValueError as err:
        if gform.looks_like_gform(raw):
            raise ValueError(ui.T("batch_bad", err=err)) from err
        missing = data.validate_columns(raw)
        raise ValueError(ui.T("batch_missing_cols", cols=missing, need=config.FEATURES)) from err
    dropped = prepared.report["pii_columns_dropped"]
    note = ui.T("batch_detected_gform", n=len(prepared.data), k=len(dropped), cols=", ".join(dropped))
    frame = prepared.data.drop(columns=[c for c in prepared.data if c.startswith("x_")])
    frame.index.name = "student_id"
    return frame, note


with tab_many:
    upload = st.file_uploader(ui.T("batch_upload"), type=["csv", "xlsx"])
    try:
        frame, note = load_batch(upload)
    except ValueError as err:
        st.error(str(err))
        st.stop()
    if note:
        st.info(note)

    n_missing = int(frame[config.FEATURES].isna().sum().sum())
    if n_missing:
        frame = gform.impute(frame, ui.impute_medians())
        st.caption(ui.T("batch_imputed", n=n_missing))

    use_ref = st.checkbox(ui.T("batch_bounds"), value=True, key="batch_use_ref")
    result = ui.score(frame, ui.profile_key(), use_ref)
    q80 = (ui.reference()["ci"][ui.profile_key()]["q80"] if use_ref
           else float(result["preference"].quantile(config.COUNSELING_QUANTILE)))

    top_n = st.slider(ui.T("batch_topn"), 10, min(500, max(10, len(result))), min(20, len(result)), 10)
    view = result.head(top_n).copy()
    flag_cols = [f"flag_{a}" for a in config.ALTERNATIVES]
    view["areas"] = view[flag_cols].apply(
        lambda r: ", ".join(i18n.alt(c.removeprefix("flag_"), L) for c, v in r.items() if v), axis=1)
    view["label"] = view["label"].map(lambda x: i18n.alt(x, L))
    cols = ["ranking", "preference", "label", "areas", "rf_anxiety_score", "d_plus", "d_minus"]
    labels = {"ranking": ui.T("rank"), "preference": i18n.feature("preference", L), "label": ui.T("res_best"),
              "areas": ui.T("batch_flags"), "rf_anxiety_score": i18n.feature("rf_anxiety_score", L),
              "d_plus": "D+", "d_minus": "D−"}
    st.dataframe(view[cols].rename(columns=labels), width="stretch")
    st.download_button(ui.T("batch_download"), result.to_csv().encode(), "topsis_ranking.csv", "text/csv")

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**{ui.T('batch_dist')}**")
        ui.show(plots.recommendation_mix(result, L))
    with c2:
        ui.show(plots.ci_histogram(result["preference"], q80, L))

    if config.TARGET in frame and frame[config.TARGET].notna().sum() >= 5:
        st.subheader(ui.T("batch_eval"))
        st.caption(ui.T("batch_eval_help"))
        labeled = frame.dropna(subset=[config.TARGET])
        rf, meta = ui.load_active()
        base, _ = ui.load_base()
        rows = {}
        names = {"active": "Model aktif" if L == "id" else "Active model",
                 "base": "Model dasar (Kaggle)" if L == "id" else "Base model (Kaggle)"}
        for key, m in {"active": rf, "base": base}.items():
            rows[names[key]] = model.metrics(labeled[config.TARGET], model.predict(m, labeled[config.FEATURES]))
        c1, c2 = st.columns([3, 2])
        with c1:
            st.table(pd.DataFrame(rows).T[["mae", "rmse", "r2"]].rename(
                columns={"mae": "MAE", "rmse": "RMSE", "r2": "R²"}).round(4))
            st.caption(f"n = {len(labeled)}")
        with c2:
            ui.show(plots.actual_vs_predicted(labeled[config.TARGET], model.predict(rf, labeled[config.FEATURES]), L))

ui.footer()
