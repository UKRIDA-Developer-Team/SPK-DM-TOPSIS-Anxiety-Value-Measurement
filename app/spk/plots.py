"""Notebook charts (and new ones) as functions that return a Figure (for st.pyplot).

Every function takes `lang` so titles and labels follow the UI language.
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

from . import config, i18n  # noqa: E402

ALT_COLORS = dict(zip(config.ALTERNATIVES, ["#4C72B0", "#55A868", "#C44E52", "#8172B2", "#CCB974"]))
CRIT_COLORS = dict(zip(config.CRITERIA, sns.color_palette("Set2", len(config.CRITERIA))))

_T = {
    "importance": {"id": "Kepentingan fitur - RF (memprediksi skor kecemasan)", "en": "Feature importance - RF (predicting anxiety score)"},
    "importance_x": {"id": "Kepentingan (Gini)", "en": "Importance (Gini)"},
    "actual": {"id": "Skor kecemasan aktual", "en": "Actual anxiety score"},
    "predicted": {"id": "Skor kecemasan prediksi", "en": "Predicted anxiety score"},
    "avp": {"id": "Aktual vs prediksi (data uji)", "en": "Actual vs predicted (test set)"},
    "residual": {"id": "Sebaran galat (aktual - prediksi)", "en": "Residuals (actual - predicted)"},
    "ci_dist": {"id": "Sebaran nilai preferensi TOPSIS (Ci)", "en": "TOPSIS preference value (Ci) distribution"},
    "q80": {"id": "Ambang Konseling (20% teratas)", "en": "Counseling threshold (top 20%)"},
    "n_students": {"id": "Jumlah siswa", "en": "Number of students"},
    "corr": {"id": "Korelasi kriteria dengan nilai preferensi (Ci)", "en": "Correlation of criteria with the preference value (Ci)"},
    "radar": {"id": "Profil posisi TOPSIS (0 = A−, 1 = A+)", "en": "TOPSIS position profile (0 = A−, 1 = A+)"},
    "top": {"id": "Top", "en": "Top"}, "mid": {"id": "Tengah", "en": "Middle"}, "bottom": {"id": "Bawah", "en": "Bottom"},
    "ci_by_label": {"id": "Sebaran Ci per label", "en": "Ci by label"},
    "most": {"id": "{n} Ci tertinggi (paling urgen)", "en": "{n} highest Ci (most urgent)"},
    "least": {"id": "{n} Ci terendah (paling tidak urgen)", "en": "{n} lowest Ci (least urgent)"},
    "student": {"id": "ID siswa", "en": "Student ID"},
    "profiles": {"id": "Perbandingan profil bobot", "en": "Comparison of weight profiles"},
    "position_x": {"id": "Posisi (0 = A−, 1 = A+)", "en": "Position (0 = A−, 1 = A+)"},
    "sens_pop": {"id": "Porsi siswa yang labelnya berubah", "en": "Share of students whose label changes"},
    "weight_change": {"id": "Perubahan bobot", "en": "Weight change"},
    "mae_by": {"id": "MAE per gender (data uji)", "en": "MAE by gender (test set)"},
    "mix_by": {"id": "Sebaran rekomendasi per gender", "en": "Recommendation mix by gender"},
    "share": {"id": "Proporsi", "en": "Share"},
    "algo": {"id": "MAE validasi silang 5-fold (lebih rendah lebih baik)", "en": "5-fold CV MAE (lower is better)"},
    "strategies": {"id": "MAE validasi silang pada data riil", "en": "CV MAE on real data"},
    "weights": {"id": "Bobot kriteria per profil", "en": "Criterion weights per profile"},
}


def _t(key, lang, **kw):
    text = _T[key].get(lang, _T[key]["id"])
    return text.format(**kw) if kw else text


def _feat(names, lang):
    return [i18n.feature(n, lang) for n in names]


def feature_importance(model, features=config.FEATURES, lang="id"):
    imp = pd.Series(model.feature_importances_, index=_feat(features, lang)).sort_values()
    fig, ax = plt.subplots(figsize=(8, 5))
    imp.plot(kind="barh", ax=ax, color="#4C72B0")
    ax.set_xlabel(_t("importance_x", lang))
    ax.set_title(_t("importance", lang))
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    return fig


def actual_vs_predicted(y_true, y_pred, lang="id"):
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.scatter(y_true, y_pred, alpha=0.3, s=10)
    lo, hi = min(np.min(y_true), np.min(y_pred)), max(np.max(y_true), np.max(y_pred))
    ax.plot([lo, hi], [lo, hi], "r--", lw=2)
    ax.set_xlabel(_t("actual", lang))
    ax.set_ylabel(_t("predicted", lang))
    ax.set_title(_t("avp", lang))
    fig.tight_layout()
    return fig


def residuals(y_true, y_pred, lang="id"):
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.hist(np.asarray(y_true) - np.asarray(y_pred), bins=40, color="#8172B2")
    ax.axvline(0, color="k", lw=1)
    ax.set_title(_t("residual", lang))
    ax.set_ylabel(_t("n_students", lang))
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def criteria_histograms(df_criteria, lang="id"):
    fig, axes = plt.subplots(2, 4, figsize=(18, 8))
    for ax, col in zip(axes.flat, config.CRITERIA):
        ax.hist(df_criteria[col], bins=20, color=CRIT_COLORS[col])
        ax.set_title(i18n.feature(col, lang))
        ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def quantile_boxes(stats: dict, cols, lang="id"):
    """Box plots rebuilt from stored quantiles (no individual rows needed)."""
    boxes = [{"label": i18n.feature(c, lang) if c in i18n.FEATURES else c.removeprefix("x_"),
              "med": s["q50"], "q1": s["q25"], "q3": s["q75"], "whislo": s["q05"], "whishi": s["q95"],
              "mean": s["mean"], "fliers": []}
             for c, s in stats.items() if c in cols]
    fig, ax = plt.subplots(figsize=(9, 0.45 * len(boxes) + 1.2))
    if boxes:
        ax.bxp(boxes, vert=False, showmeans=True)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    return fig


def ci_histogram(preference, q80=None, lang="id"):
    """Notebook viz 1."""
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.hist(preference, bins=30, color="#4C72B0", edgecolor="white")
    if q80 is not None:
        ax.axvline(q80, color="#C44E52", ls="--", lw=1.5, label=f"{_t('q80', lang)} = {q80:.3f}")
        ax.legend()
    ax.set_title(_t("ci_dist", lang))
    ax.set_xlabel(i18n.feature("preference", lang))
    ax.set_ylabel(_t("n_students", lang))
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def preference_correlation(result, lang="id"):
    """Notebook viz 3: correlation of each criterion with Ci."""
    corr = result[config.CRITERIA + ["preference"]].corr()["preference"].drop("preference").sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(_feat(corr.index, lang), corr.values, color=["#C44E52" if v > 0 else "#4C72B0" for v in corr.values])
    ax.axhline(0, color="k", lw=0.8)
    ax.set_title(_t("corr", lang))
    ax.set_ylabel("r (Pearson)")
    ax.tick_params(axis="x", rotation=35)
    plt.setp(ax.get_xticklabels(), ha="right")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


def matrix_heatmap(matrix: pd.DataFrame, title: str, fmt=".2f", cmap="coolwarm", center=0):
    fig, ax = plt.subplots(figsize=(0.55 * matrix.shape[1] + 3, 0.45 * matrix.shape[0] + 1.5))
    sns.heatmap(matrix, annot=True, fmt=fmt, cmap=cmap, center=center, ax=ax, annot_kws={"size": 7})
    ax.set_title(title)
    fig.tight_layout()
    return fig


def position_radar(result, positions, n=100, lang="id"):
    """Notebook viz 6, averaged over the top, middle and bottom n students by Ci."""
    ordered = result.sort_values("preference", ascending=False)
    n = min(n, max(1, len(ordered) // 3))
    mid = len(ordered) // 2 - n // 2
    groups = {
        f"{_t('top', lang)} {n}": ordered.head(n),
        f"{_t('mid', lang)} {n}": ordered.iloc[mid:mid + n],
        f"{_t('bottom', lang)} {n}": ordered.tail(n),
    }
    labels = config.CRITERIA
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(8, 8), subplot_kw=dict(polar=True))
    for label, group in groups.items():
        values = positions.loc[group.index, labels].mean().tolist()
        values += values[:1]
        ax.plot(angles, values, linewidth=1, label=label)
        ax.fill(angles, values, alpha=0.15)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(_feat(labels, lang), fontsize=8)
    ax.set_ylim(0, 1)
    ax.set_title(_t("radar", lang), pad=30)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
    fig.tight_layout()
    return fig


def ci_by_label(result, lang="id", suffix=""):
    fig, axes = plt.subplots(2, 3, figsize=(15, 8), sharex=True)
    axes = axes.flat
    for ax, alt in zip(axes, config.ALTERNATIVES):
        subset = result.loc[result["label"] == alt, "preference"]
        ax.hist(subset, bins=20, color=ALT_COLORS[alt])
        ax.set_title(f"{i18n.alt(alt, lang)} (n={len(subset)})")
        ax.grid(alpha=0.3)
    axes[-1].axis("off")
    fig.suptitle(_t("ci_by_label", lang) + suffix)
    fig.supxlabel(i18n.feature("preference", lang))
    fig.supylabel(_t("n_students", lang))
    fig.tight_layout()
    return fig


def top_bottom(result, n=10, lang="id"):
    """Notebook viz 4+5: the n most and n least urgent students."""
    top, bottom = result.nlargest(n, "preference"), result.nsmallest(n, "preference")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))
    for ax, part, color, key in ((ax1, top, "tomato", "most"), (ax2, bottom, "mediumseagreen", "least")):
        ax.barh(part.index.astype(str), part["preference"], color=color)
        ax.invert_yaxis()
        ax.set_title(_t(key, lang, n=len(part)))
        ax.set_xlabel(i18n.feature("preference", lang))
        ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    return fig


def model_comparison(results: dict, lang="id"):
    comparison = pd.DataFrame(
        {name: r["label"].value_counts() for name, r in results.items()}
    ).reindex(config.ALTERNATIVES).fillna(0).astype(int)
    comparison.index = [i18n.alt(a, lang) for a in comparison.index]
    fig, ax = plt.subplots(figsize=(9, 5))
    comparison.plot(kind="bar", ax=ax, rot=0)
    ax.set_title(_t("profiles", lang))
    ax.set_ylabel(_t("n_students", lang))
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig, comparison


def position_bars(steps: pd.DataFrame, lang="id"):
    """One student: position between A- and A+ on each criterion, annotated with its weight."""
    order = steps["position"].sort_values().index
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.barh(_feat(order, lang), steps.loc[order, "position"], color=[CRIT_COLORS[c] for c in order])
    for y, c in enumerate(order):
        ax.text(1.02, y, f"w={steps.loc[c, 'w']:.3f}", va="center", fontsize=8)
    ax.axvline(0.5, color="#999999", ls=":", lw=1)
    ax.set_xlim(0, 1.15)
    ax.set_xlabel(_t("position_x", lang))
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    return fig


def weights_heatmap(profiles: dict, lang="id"):
    """criteria x profile weights."""
    w = pd.DataFrame(profiles).reindex(config.CRITERIA)
    w.index = _feat(w.index, lang)
    return matrix_heatmap(w, _t("weights", lang), fmt=".3f", cmap="Blues", center=None)


def population_sensitivity(table: pd.DataFrame, lang="id"):
    t = table.copy()
    t.index = _feat(t.index, lang)
    t.columns = [f"{d:+.0%}" for d in t.columns]
    fig = matrix_heatmap(t, _t("sens_pop", lang), fmt=".1%", cmap="Reds", center=None)
    fig.axes[0].set_xlabel(_t("weight_change", lang))
    return fig


def fairness_mae(frame: pd.DataFrame, lang="id"):
    """frame index = gender, columns mae (and n)."""
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.bar(frame.index.astype(str), frame["mae"], color=["#C44E52", "#4C72B0", "#55A868"][:len(frame)])
    for i, (m, n) in enumerate(zip(frame["mae"], frame["n"])):
        ax.text(i, m, f"{m:.3f}\n(n={n})", ha="center", va="bottom", fontsize=8)
    ax.set_title(_t("mae_by", lang))
    ax.set_ylim(0, frame["mae"].max() * 1.3)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig


def recommendation_mix_by_group(result: pd.DataFrame, group: pd.Series, lang="id"):
    mix = pd.crosstab(group, result["label"], normalize="index").reindex(
        columns=config.ALTERNATIVES).fillna(0)
    fig, ax = plt.subplots(figsize=(8, 3.5))
    left = np.zeros(len(mix))
    for alt in config.ALTERNATIVES:
        ax.barh(mix.index.astype(str), mix[alt], left=left, color=ALT_COLORS[alt], label=i18n.alt(alt, lang))
        left += mix[alt].to_numpy()
    ax.set_xlim(0, 1)
    ax.set_xlabel(_t("share", lang))
    ax.set_title(_t("mix_by", lang))
    ax.legend(fontsize=8, ncol=5, loc="upper center", bbox_to_anchor=(0.5, -0.25), frameon=False)
    fig.tight_layout()
    return fig


def metric_bars(values: dict, title_key: str, highlight: str | None = None, lang="id"):
    s = pd.Series(values).sort_values(ascending=False)
    fig, ax = plt.subplots(figsize=(8, 0.45 * len(s) + 1.2))
    colors = ["#C44E52" if k == highlight else "#4C72B0" for k in s.index]
    ax.barh(s.index, s.values, color=colors)
    for y, v in enumerate(s.values):
        ax.text(v, y, f" {v:.3f}", va="center", fontsize=8)
    ax.set_title(_t(title_key, lang))
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    return fig


def recommendation_mix(result: pd.DataFrame, lang="id"):
    """Notebook viz 7."""
    counts = result["label"].value_counts().reindex(config.ALTERNATIVES).fillna(0).astype(int)
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.bar([i18n.alt(a, lang) for a in counts.index], counts.values,
           color=[ALT_COLORS[a] for a in counts.index])
    for i, v in enumerate(counts.values):
        ax.text(i, v, str(v), ha="center", va="bottom", fontsize=9)
    ax.set_ylabel(_t("n_students", lang))
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    return fig
