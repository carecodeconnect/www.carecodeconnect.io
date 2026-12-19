#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "numpy>=1.26", "scipy>=1.11"]
# ///
"""Every number the page quotes, computed from the published CSV and written to
`_variables.yml` for Quarto to interpolate.

Why: the prose used to carry hand-typed percentages. Each re-judge or vocabulary
change silently made a dozen of them wrong, and the only guard was remembering
to re-check every sentence. Now the page holds `{{< var jobskills.x >}}` and the
figures regenerate with the data. If a number appears in the text, it is defined
HERE — never typed into index.qmd.

Owns the whole `jobskills:` block, so it is the single writer of _variables.yml.
Run it after scripts/skill-clusters.py has refreshed the CSV."""
from __future__ import annotations

import datetime as dt
import itertools
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
WWW = HERE.parent.parent
CSV = HERE / "data" / "ai-data-job-skills.csv"
df = pd.read_csv(CSV)
VOCAB = json.load(open(HERE / "data" / "skills.json"))
LABEL = {v["id"]: v["label"] for v in VOCAB}
REQ = [c for c in df.columns if c.startswith("req_")]
rate = df.groupby("family")[REQ].mean().mul(100)
counts = df["family"].value_counts()

AREA: dict[str, list[str]] = {}
for v in VOCAB:
    AREA.setdefault(v["area"], []).append(v["id"])


def key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


# Labels are title-cased for chart axes ("Model serving"), which reads wrong
# mid-sentence. Lowercase the first word unless it is a name or an acronym —
# "Python", "SQL", "R", "dbt modelling" must keep their case.
PROPER = {"python", "sql", "r", "rag", "nlp", "bi", "mlops", "llm", "ci", "rust",
          "scala", "java", "typescript", "spark", "dbt", "recsys", "genai", "ml", "ai"}


def sentence(label: str) -> str:
    head = label.split()[0]
    if head.isupper() or head.lower() in PROPER or not head[0].isupper():
        return label
    return label[0].lower() + label[1:]


out: dict[str, object] = {
    "n_ads": f"{len(df):,}",
    "n_skills": len(REQ),
    "n_areas": len(AREA),
    "n_titles": len(counts),
    "vocab_date": pd.Timestamp.today().strftime("%Y-%m-%d"),
    "months": f"{df['month'].min()} to {df['month'].max()}",
}

# ── per-title counts and shares ──────────────────────────────────────────────
for fam, n in counts.items():
    out[f"n_{key(fam)}"] = f"{n:,}"
    out[f"pct_{key(fam)}"] = f"{100 * n / len(df):.0f}"

# ── pairwise distances between requirement profiles ──────────────────────────
fams = list(rate.index)
dist = {
    tuple(sorted((a, b))): float(np.linalg.norm((rate.loc[a].values - rate.loc[b].values) / 100))
    for a, b in itertools.combinations(fams, 2)
}
for (a, b), v in dist.items():
    out[f"d_{key(a)}__{key(b)}"] = f"{v:.2f}"
# nearest neighbour of each title, by name and distance
for f in fams:
    near = sorted(((v, (a if b == f else b)) for (a, b), v in dist.items() if f in (a, b)))[0]
    out[f"near_{key(f)}"] = near[1]
    out[f"near_d_{key(f)}"] = f"{near[0]:.2f}"
closest = min(dist.items(), key=lambda kv: kv[1])
out["closest_pair_a"], out["closest_pair_b"] = closest[0]
out["closest_pair_d"] = f"{closest[1]:.2f}"

# ── per-skill shares, overall and per title ──────────────────────────────────
overall = df[REQ].mean().mul(100).sort_values(ascending=False)
for i, (c, v) in enumerate(overall.items(), 1):
    if i <= 8:
        out[f"top{i}_skill"] = sentence(LABEL.get(c[4:], c[4:]))
        out[f"top{i}_pct"] = f"{v:.0f}"
for c, v in overall.items():
    out[f"all_{c[4:]}"] = f"{v:.0f}"
tail = list(overall.items())[-5:]
out["tail_skills"] = ", ".join(f"{sentence(LABEL.get(c[4:], c[4:]))} {v:.0f}%" for c, v in tail)
for fam in fams:
    for c in REQ:
        out[f"{key(fam)}_{c[4:]}"] = f"{rate.loc[fam, c]:.0f}"

# ── skill AREAS, Data Scientist vs AI Engineer ───────────────────────────────
for area, ids in AREA.items():
    cols = [f"req_{i}" for i in ids if f"req_{i}" in df.columns]
    if not cols:
        continue
    for fam in ("Data Scientist", "AI Engineer"):
        d = df[df["family"] == fam]
        out[f"area_{key(area)}_{key(fam)}"] = f"{100 * (d[cols].sum(axis=1) > 0).mean():.0f}"

# ── odds and ends the prose leans on ─────────────────────────────────────────
out["ai_no_python"] = f"{100 * (df.loc[df.family == 'AI Engineer', 'req_python'] == 0).mean():.0f}"
CORE = 30
core = {f: {c[4:] for c in REQ if rate.loc[f, c] >= CORE} for f in fams}
out["core_pct"] = CORE
shared = core["Data Scientist"] & core["AI Engineer"] & core["ML Engineer"]
out["core_shared"] = ", ".join(sorted(sentence(LABEL.get(s, s)) for s in shared))
out["n_core_shared"] = len(shared)
out["n_core_ds_ai"] = len(core["Data Scientist"] & core["AI Engineer"])

# ── does an inference background transfer to AI-engineering work? ────────────
# Asked directly (owner, 2026-10-08): does a Data Scientist's statistics help
# with evals, and with LLMOps? Measured WITHIN the engineering families, because
# across the whole pool the family mix hides it — a textbook Simpson's paradox.
eng = df[df.family.isin(["AI Engineer", "ML Engineer"])]
out["n_eng_ads"] = f"{len(eng):,}"
for a, b, name in [("model_evaluation", "experimentation", "evals_ab"),
                   ("model_evaluation", "statistics", "evals_stats"),
                   ("llm_observability", "statistics", "obs_stats"),
                   ("model_evaluation", "llm_observability", "evals_obs")]:
    A, B = f"req_{a}", f"req_{b}"
    base = eng[B].mean()
    given = eng[eng[A] == 1][B].mean()
    out[f"lift_{name}"] = f"{given / base:.1f}" if base else "n/a"
    out[f"pct_{name}_given"] = f"{given * 100:.0f}"
    out[f"pct_{name}_base"] = f"{base * 100:.0f}"
# the reverse direction, which is the one a job-seeker cares about
base_ev = eng["req_model_evaluation"].mean()
out["pct_evals_base_eng"] = f"{base_ev * 100:.0f}"
for src, name in [("experimentation", "from_ab"), ("statistics", "from_stats"), ("product_analytics", "from_prodanalytics")]:
    c = f"req_{src}"
    out[f"pct_evals_{name}"] = f"{eng[eng[c] == 1]['req_model_evaluation'].mean() * 100:.0f}"

# ── Conway's 2010 Venn, measured (see build_conway.py for the mapping) ───────
CONWAY = {
    "hacking": ["python", "sql", "r", "scala_java", "typescript", "systems_lang",
                "software_engineering", "apis_services", "cicd_testing", "containers", "cloud",
                "mlops_tooling", "model_serving", "pipelines_etl", "orchestration",
                "spark_distributed", "streaming", "warehouse", "dbt_modelling"],
    "maths": ["statistics", "experimentation", "causal_inference", "forecasting", "time_series",
              "quant_research", "classical_ml", "deep_learning", "nlp", "computer_vision",
              "recsys_ranking"],
    "domain": ["stakeholder_comms", "customer_facing", "developer_advocacy", "product_analytics",
               "research", "bi_dashboards", "data_governance"],
}
mem = {}
for k, ids in CONWAY.items():
    cols = [f"req_{i}" for i in ids if f"req_{i}" in df.columns]
    mem[k] = df[cols].sum(axis=1) > 0
H, M, S = mem["hacking"], mem["maths"], mem["domain"]
for label, mask in [("all_three", H & M & S), ("danger_zone", H & ~M & S),
                    ("ml_only", H & M & ~S), ("trad_research", ~H & M & S)]:
    out[f"conway_{label}"] = f"{100 * mask.mean():.0f}"
# the part Conway has no circle for: the GenAI stack
GENAI = ["llm_apps", "agents", "rag", "model_evaluation", "fine_tuning", "llm_observability",
         "responsible_ai", "conversational_ai"]
gcols = [f"req_{g}" for g in GENAI if f"req_{g}" in df.columns]
gen = df[gcols].sum(axis=1) > 0
out["conway_outside_pct"] = f"{100 * gen.mean():.0f}"
out["conway_outside_n"] = f"{len(gcols)}"
for fam in ["AI Engineer", "Data Scientist", "Data Analyst", "Data Engineer"]:
    out[f"genai_{key(fam)}"] = f"{100 * gen[df.family == fam].mean():.0f}"

# ── our own 2026 Venn (circles defined in build_conway.py — keep in step) ────
# The diagram no longer prints percentages, so every region share quoted on the
# page comes from here (owner, 2026-10-08).
OURS = {
    "swe": ["software_engineering", "apis_services", "cicd_testing", "containers", "cloud",
            "mlops_tooling", "model_serving", "pipelines_etl", "orchestration",
            "spark_distributed", "streaming", "warehouse", "dbt_modelling", "typescript",
            "systems_lang", "scala_java"],
    "inference": ["statistics", "experimentation", "causal_inference", "forecasting",
                  "time_series", "quant_research", "classical_ml", "product_analytics",
                  "bi_dashboards"],
    "llm": ["llm_apps", "agents", "rag", "model_evaluation", "fine_tuning",
            "llm_observability", "responsible_ai", "conversational_ai", "nlp", "deep_learning"],
}
om = {}
for k, ids in OURS.items():
    cols = [f"req_{i}" for i in ids if f"req_{i}" in df.columns]
    om[k] = df[cols].sum(axis=1) > 0
A, B, C = om["swe"], om["inference"], om["llm"]
for label, mask in [("swe", A), ("inference", B), ("llm", C),
                    ("datascience", A & B & C), ("aieng", A & ~B & C),
                    ("analytics", A & B & ~C), ("research", ~A & B & C)]:
    out[f"v26_{label}"] = f"{100 * mask.mean():.0f}"
# The centre region is a PRACTICE, not the job title of the same name — a
# reader seeing "data science" in the middle will otherwise take it to mean
# Data Scientist ads require all three circles, and most of them do not.
# These three say who is actually in there.
out["v26_centre_data_scientist_titled"] = f"{100 * (df.family[A & B & C] == 'Data Scientist').mean():.0f}"
out["v26_centre_ai_engineer_titled"] = f"{100 * (df.family[A & B & C] == 'AI Engineer').mean():.0f}"
out["v26_data_scientist_in_centre"] = f"{100 * (A & B & C)[df.family == 'Data Scientist'].mean():.0f}"
out["v26_data_scientist_in_llm"] = f"{100 * C[df.family == 'Data Scientist'].mean():.0f}"

# AI Engineering is the heir to Conway's danger zone: shipping without inference.
out["v26_aieng_titled"] = f"{100 * (df.family[A & ~B & C] == 'AI Engineer').mean():.0f}"

# ── where did Conway's "machine learning" lens go? (owner, 2026-10-08) ───────
# Checked rather than assumed: the first draft claimed ML had "spread across all
# three circles", which the data contradicts — it is named in 1 ad in 5.
cml, dlrn = df.req_classical_ml == 1, df.req_deep_learning == 1
ml_any = cml | dlrn
LLMSTACK = ["llm_apps", "agents", "rag", "fine_tuning", "llm_observability", "conversational_ai"]
llm_stack = df[[f"req_{i}" for i in LLMSTACK if f"req_{i}" in df.columns]].sum(axis=1) > 0
for lab, m in [("classical", cml), ("deep", dlrn), ("any", ml_any),
               ("llmstack", llm_stack), ("llm_no_ml", llm_stack & ~ml_any),
               ("ml_no_llm", ml_any & ~llm_stack)]:
    out[f"ml_{lab}_pct"] = f"{100 * m.mean():.0f}"
out["ml_any_n"] = f"{int(ml_any.sum()):,}"
# ML ads are MORE engineering-bound than the rest, not less
out["ml_serving_pct"] = f"{100 * df.req_model_serving[ml_any].mean():.0f}"
out["ml_serving_rest_pct"] = f"{100 * df.req_model_serving[~ml_any].mean():.0f}"
out["ml_in_centre_pct"] = f"{100 * ((Hh_ := H & M & S)[ml_any]).mean():.0f}"
out["ml_in_conway_ml_pct"] = f"{100 * ((H & M & ~S)[ml_any]).mean():.0f}"
for fam in ["Data Scientist", "AI Engineer", "ML Engineer", "Research Scientist"]:
    g = df[df.family == fam]
    out[f"mlfam_{key(fam)}_classical"] = f"{100 * g.req_classical_ml.mean():.0f}"
    out[f"mlfam_{key(fam)}_deep"] = f"{100 * g.req_deep_learning.mean():.0f}"
    out[f"mlfam_{key(fam)}_llm"] = f"{100 * llm_stack[df.family == fam].mean():.0f}"

# ── building/training a model vs calling one over an API (owner, 2026-10-08) ─
# The vocabulary calls both "AI work"; the ads do not treat them as one job.
TRAIN_S = ["classical_ml", "deep_learning", "fine_tuning", "computer_vision", "recsys_ranking"]
CALL_S = ["llm_apps", "agents", "rag", "llm_observability", "conversational_ai"]
_tr = df[[f"req_{i}" for i in TRAIN_S if f"req_{i}" in df.columns]].sum(axis=1) > 0
_ca = df[[f"req_{i}" for i in CALL_S if f"req_{i}" in df.columns]].sum(axis=1) > 0
out["bc_train"] = f"{100 * _tr.mean():.0f}"
out["bc_call"] = f"{100 * _ca.mean():.0f}"
out["bc_both"] = f"{100 * (_tr & _ca).mean():.0f}"
out["bc_call_only"] = f"{100 * (_ca & ~_tr).mean():.0f}"
out["bc_train_only"] = f"{100 * (_tr & ~_ca).mean():.0f}"
out["bc_finetune"] = f"{100 * df.req_fine_tuning.mean():.0f}"
for _f in df.family.unique():
    _g = df.family == _f
    out[f"bc_{key(_f)}_train"] = f"{100 * _tr[_g].mean():.0f}"
    out[f"bc_{key(_f)}_call"] = f"{100 * _ca[_g].mean():.0f}"

# ── would "machine learning" earn a circle of its own? (owner, 2026-10-08) ──
# Tested rather than asserted, because readers ask why Conway's ML lens is gone.
MLSET = ["classical_ml", "deep_learning", "computer_vision", "recsys_ranking"]
mlc = df[[f"req_{i}" for i in MLSET if f"req_{i}" in df.columns]].sum(axis=1) > 0
out["mlc_pct"] = f"{100 * mlc.mean():.0f}"
out["mlc_n"] = f"{int(mlc.sum()):,}"
out["mlc_inside_any_pct"] = f"{100 * (mlc & (A | B | C))[mlc].mean():.1f}"
out["mlc_alone_n"] = f"{int((mlc & ~A & ~B & ~C).sum())}"
out["mlc_in_centre_pct"] = f"{100 * (mlc & A & B & C)[mlc].mean():.0f}"
for nm, X in [("swe", A), ("inf", B), ("llm", C)]:
    out[f"mlc_covers_{nm}"] = f"{100 * mlc[X].mean():.0f}"
# Conway's label, tested against his own region
out["conway_ml_label_fit"] = f"{100 * mlc[H & M & ~S].mean():.0f}"
out["conway_centre_ml_fit"] = f"{100 * mlc[H & M & S].mean():.0f}"

# ── data governance: the Analytics/Data Engineer branch vs everywhere else ───
# The executive summary contrasts that pair with the rest of the sample, so the
# "elsewhere" baseline needs a variable too — the per-family figures it sits
# beside already come from the family x skill loop above.
BRANCH = ["Analytics Engineer", "Data Engineer"]
out["data_governance_elsewhere"] = (
    f"{100 * df.loc[~df.family.isin(BRANCH), 'req_data_governance'].mean():.0f}"
)

# ── figures the published CSV cannot carry ───────────────────────────────────
# The CSV exports Jev's binary req_* flag and nothing else, so the Method
# section's two cross-checks — the open-vocabulary extraction totals, and the
# machine-learning agreement between Jev and Haiku — are exported from the Pi
# into these JSON files instead. They are read here rather than typed into the
# page, which keeps the rule: if a number appears in the text, it is defined in
# this script. Regenerate them with sql/mentions-summary.sql and
# sql/ml-crosscheck.sql.
def carry(name: str, prefix: str, follows_csv: bool = False) -> None:
    """Fold a sibling script's JSON into the variables.

    `follows_csv` marks a file that is DERIVED from the published CSV by another
    build script. If that script has not been re-run since the CSV changed, the
    numbers carried here are the previous pool's, and nothing downstream notices:
    on 2026-10-13 ten c26_* figures shipped one refresh stale because build_stats
    ran before build_circles. Staleness is now an error, not a convention.
    """
    f = HERE / "data" / f"{name}.json"
    if not f.exists():
        print(f"  WARNING: {f.name} missing — the page's {prefix}* vars will not resolve")
        return
    if follows_csv and f.stat().st_mtime < CSV.stat().st_mtime:
        raise SystemExit(
            f"  STALE: {f.name} is older than {CSV.name}. It is derived from the CSV, so "
            f"its {prefix}* figures are from the previous pool.\n"
            f"  Re-run the script that writes it (build_{name.split('-')[0]}.py) before this one."
        )
    for k, v in json.load(open(f)).items():
        if k.startswith("_"):
            continue
        name = f"{prefix}{k}"
        assert name not in out, f"{f.name} key {k!r} would overwrite computed variable {name}"
        out[name] = f"{v:,}" if isinstance(v, int) and v >= 1_000 else v


carry("circles-2026", "c26_", follows_csv=True)
carry("mentions-summary", "mentions_")
carry("judge", "judge_")

# ── is "shipping" a separate skill set from "building"? (owner, 2026-10-08) ──
DEP = ["model_serving", "mlops_tooling", "containers", "cloud", "orchestration", "cicd_testing"]
BUILD = ["software_engineering", "apis_services", "typescript", "systems_lang", "scala_java"]
dcols = [f"req_{i}" for i in DEP if f"req_{i}" in df.columns]
bcols = [f"req_{i}" for i in BUILD if f"req_{i}" in df.columns]
dep, bld = df[dcols].sum(axis=1) > 0, df[bcols].sum(axis=1) > 0
out["pct_build_and_deploy"] = f"{100 * (dep & bld).mean():.0f}"
out["pct_build_only"] = f"{100 * (bld & ~dep).mean():.0f}"
out["pct_deploy_only"] = f"{100 * (dep & ~bld).mean():.0f}"
out["all_model_serving_pct"] = f"{100 * df['req_model_serving'].mean():.0f}"

# ── the title-distance diagram ───────────────────────────────────────────────
# Quarto does NOT expand `{{< var >}}` inside a ```{mermaid}``` block, so the
# numbers there cannot come from _variables.yml like the rest of the page. The
# whole block is generated here instead and spliced in with `{{< include >}}`,
# and every edge uses the ---|"text"| form: Mermaid 11 rejects quoted text in
# the dotted `-. "text" .-` form, which broke the whole diagram. The three
# nearest-neighbour edges are dashed with linkStyle instead.
# which keeps the rule intact: no figure in the page is typed by hand.
def nd(a: str, b: str) -> str:
    k = f"d_{key(a)}__{key(b)}"
    return out[k] if k in out else out[f"d_{key(b)}__{key(a)}"]


def node(code: str, fam: str) -> str:
    return f'    {code}["{fam}<br/>n = {out["n_" + key(fam)]}"]'


# Edge labels are READ from the two profiles, not typed. They used to be typed
# ("statistics, forecasting" between Quantitative Researcher and Data Scientist,
# where statistics differs by nine points and quant research by sixty-three),
# and nothing re-checked them when the pool moved. Each label now names the two
# skills the left title requires most beyond the right one, then the reverse.
SHORT = {"stakeholder_comms": "stakeholders", "customer_facing": "customer-facing",
         "software_engineering": "software engineering", "mentoring_leadership": "mentoring",
         "quant_research": "quant research", "systems_lang": "Rust / C++ / Go",
         "spark_distributed": "Spark", "pipelines_etl": "pipelines", "bi_dashboards": "BI",
         "dbt_modelling": "dbt", "llm_apps": "LLM apps", "model_evaluation": "evals",
         "cloud": "cloud", "orchestration": "orchestration", "mlops_tooling": "MLOps",
         "model_serving": "serving", "apis_services": "APIs", "containers": "containers",
         "warehouse": "warehouse", "developer_advocacy": "developer advocacy",
         "classical_ml": "classical ML", "responsible_ai": "responsible AI"}


def _short(col: str) -> str:
    return SHORT.get(col[4:]) or sentence(LABEL.get(col[4:], col[4:]))


def edge(ca: str, fa: str, cb: str, fb: str, k: int = 2) -> str:
    d = rate.loc[fa] - rate.loc[fb]
    left = ", ".join(_short(c) for c in d.nlargest(k).index)
    right = ", ".join(_short(c) for c in (-d).nlargest(k).index)
    return f'    {ca} ---|"{nd(fa, fb)}<br/>{left} ↔<br/>{right}"| {cb}'


MERMAID = f"""```{{mermaid}}
%%| fig-width: 7
%%| fig-height: 9
%%| fig-align: center
%%{{init: {{"theme": "neutral", "fontSize": 15, "flowchart": {{"curve": "basis", "nodeSpacing": 38, "rankSpacing": 55}}}}}}%%
flowchart TB
{node("QR", "Quantitative Researcher")}
{node("DS", "Data Scientist")}
{node("DA", "Data Analyst")}
{node("AE", "Analytics Engineer")}
{node("DE", "Data Engineer")}
{node("ML", "ML Engineer")}
{node("RS", "Research Scientist")}
{node("AI", "AI Engineer")}
{node("FD", "Forward Deployed")}
{node("AA", "AI Automation")}
{edge("QR", "Quantitative Researcher", "DS", "Data Scientist")}
{edge("DA", "Data Analyst", "DS", "Data Scientist")}
{edge("AE", "Analytics Engineer", "DA", "Data Analyst")}
{edge("DE", "Data Engineer", "AE", "Analytics Engineer")}
{edge("DS", "Data Scientist", "ML", "ML Engineer")}
{edge("RS", "Research Scientist", "ML", "ML Engineer")}
{edge("ML", "ML Engineer", "AI", "AI Engineer")}
    DS ---|"{nd("AI Engineer", "Data Scientist")} direct"| AI
{edge("AI", "AI Engineer", "FD", "Forward Deployed")}
{edge("AA", "AI Automation", "AI", "AI Engineer")}
    linkStyle 5,7,8 stroke-dasharray: 6 5;
    classDef inf fill:#dbe8f8,stroke:#0072B2,color:#0b0b0b;
    classDef eng fill:#fde3d8,stroke:#D55E00,color:#0b0b0b;
    classDef data fill:#e4dde9,stroke:#882255,color:#0b0b0b;
    classDef hinge fill:#0072B2,stroke:#0072B2,color:#ffffff;
    class QR,DA,DS inf;
    class AI,FD,RS,AA eng;
    class AE,DE data;
    class ML hinge;
```
"""
mp = HERE / "_titles-diagram.qmd"
mp.write_text("<!-- GENERATED by build_stats.py — do not edit; Quarto cannot expand vars inside a mermaid block. -->\n" + MERMAID)
print(f"wrote {mp.name}")

# ── shipping vs modelling (owner, 2026-10-13) ───────────────────────────────
# Conway's "hacking skills" meant manipulating data with code. Today's ads ask
# for running the result in production. These measure how far that reaches,
# WITHOUT claiming when it arrived: the sample is one year and has no baseline.
SHIP = ["model_serving", "mlops_tooling", "containers", "cicd_testing", "cloud", "orchestration"]
AIML = ["classical_ml", "deep_learning", "nlp", "computer_vision", "llm_apps", "agents",
        "rag", "fine_tuning", "conversational_ai"]
_ship = df[[f"req_{i}" for i in SHIP if f"req_{i}" in df.columns]].sum(axis=1) > 0
_aiml = df[[f"req_{i}" for i in AIML if f"req_{i}" in df.columns]].sum(axis=1) > 0
# Shipping is an ADDITION to modelling, not a replacement — so the measure that
# matters is the conjunction, and the conditional: of the ads that ask for a
# model, how many also ask for it to run in production.
out["pct_model_and_ship"] = f"{100 * (_ship & _aiml).mean():.0f}"
out["pct_model_not_ship"] = f"{100 * (~_ship & _aiml).mean():.0f}"
for _f in ["Data Scientist", "AI Engineer", "ML Engineer"]:
    _m = df.family == _f
    out[f"both_{key(_f)}"] = f"{100 * (_ship & _aiml)[_m].mean():.0f}"
    out[f"ship_given_model_{key(_f)}"] = f"{100 * _ship[_m & _aiml].mean():.0f}"
    out[f"model_only_{key(_f)}"] = f"{100 * (~_ship & _aiml)[_m].mean():.0f}"
out["pct_ship_all"] = f"{100 * _ship.mean():.0f}"
out["pct_aiml_all"] = f"{100 * _aiml.mean():.0f}"
for _f in ["Data Scientist", "AI Engineer", "ML Engineer", "Data Engineer", "Data Analyst"]:
    _m = df.family == _f
    out[f"ship_{key(_f)}"] = f"{100 * _ship[_m].mean():.0f}"
    out[f"aiml_{key(_f)}"] = f"{100 * _aiml[_m].mean():.0f}"

# ── evals: the one engineering skill an inference background buys ───────────
# Asked 2026-10-13. Within the engineering titles, does requiring experimentation
# or statistics predict requiring evals — and does it predict LLMOps too? The
# odds ratios are what separate "travels together" from "is the same thing".
from scipy.stats import fisher_exact  # noqa: E402

_eng = df[df.family.isin(["AI Engineer", "ML Engineer"])]


def _odds(outcome: str, given: str) -> tuple[float, float]:
    c = _eng[f"req_{given}"] == 1
    o = _eng[f"req_{outcome}"] == 1
    return fisher_exact([[(o & c).sum(), (~o & c).sum()], [(o & ~c).sum(), (~o & ~c).sum()]])


for _out, _giv, _name in [("model_evaluation", "experimentation", "evals_ab"),
                          ("model_evaluation", "statistics", "evals_stats"),
                          ("llm_observability", "experimentation", "obs_ab"),
                          ("llm_observability", "statistics", "obs_stats")]:
    _or, _p = _odds(_out, _giv)
    out[f"or_{_name}"] = f"{_or:.1f}"
    out[f"p_{_name}"] = "<0.001" if _p < 0.001 else f"{_p:.2f}"
out["pct_obs_base_eng"] = f"{100 * _eng.req_llm_observability.mean():.0f}"
out["pct_obs_from_stats"] = f"{100 * _eng.req_llm_observability[_eng.req_statistics == 1].mean():.0f}"

# ── figures that used to arrive in a JSON, now computed from the published data ──
# scripts/eda-export.sh writes both files straight from the jobcrawler DB, so the
# page has ONE source of truth. Carrying these in a hand-maintained JSON meant the
# guard could not see them: it scans index.qmd and cannot check a number typed into
# a carrier. Anything derivable from the CSVs is derived here.
MENT = HERE / "data" / "skill-mentions.csv"
if MENT.exists():
    mp = pd.read_csv(MENT, keep_default_na=False)
    out["mentions_total"] = f"{int(mp.n_mentions.sum()):,}"
    out["mentions_phrases"] = f"{len(mp):,}"
    out["mentions_phrases_in_10_ads_or_more"] = f"{int((mp.n_jobs >= 10).sum()):,}"
    out["mentions_pct_mapped"] = f"{100 * mp.loc[mp.mapped_to != '', 'n_mentions'].sum() / mp.n_mentions.sum():.0f}"

# The machine-learning cross-check, from the per-ad flags the second pass wrote.
# Population note: selected on the judge's role_family, not the title regex, which
# is why its n differs from n_data_scientist — the page says so.
if "names_ml" in df.columns and str(df["names_ml"].iloc[0]) != "":
    ds = df[df.role_family == "data_scientist"]
    silent = ds[ds.names_ml == 0]
    out["mlx_ds_ads"] = f"{len(ds):,}"
    out["mlx_silent_ads"] = f"{len(silent):,}"
    out["mlx_silent_naming_tool"] = f"{int(silent.names_ml_tool.sum()):,}"
    out["mlx_silent_naming_tool_pct"] = f"{100 * silent.names_ml_tool.mean():.0f}"
    out["mlx_silent_nothing"] = f"{int((silent.names_ml_tool == 0).sum()):,}"
    out["mlx_silent_nothing_pct"] = f"{100 * (silent.names_ml_tool == 0).sum() / len(ds):.0f}"
    out["mlx_haiku_named"] = f"{100 * ds.names_ml.mean():.0f}"
    out["mlx_implied_total_pct"] = f"{100 * ((ds.names_ml == 1) | (ds.names_ml_tool == 1)).mean():.0f}"
    out["mlx_jev_required"] = f"{100 * ds[[c for c in ('req_classical_ml', 'req_deep_learning') if c in ds]].max(axis=1).mean():.0f}"
    # agreement between the two passes on machine learning, over the same ads
    jev = ds[[c for c in ("req_classical_ml", "req_deep_learning") if c in ds]].max(axis=1)
    hai = ds.names_ml_required
    po = (jev == hai).mean()
    pe = jev.mean() * hai.mean() + (1 - jev.mean()) * (1 - hai.mean())
    out["mlx_kappa"] = f"{(po - pe) / (1 - pe):.2f}"
    out["mlcheck_kappa"] = out["mlx_kappa"]
    out["mlcheck_all_jev_mentioned"] = f"{100 * df[[c for c in ('req_classical_ml', 'req_deep_learning') if c in df]].max(axis=1).mean():.0f}"
    out["mlcheck_all_haiku_named"] = f"{100 * df.names_ml.mean():.0f}"
    out["mlx_haiku_required"] = f"{100 * ds.names_ml_required.mean():.0f}"
    out["mlcheck_all_jev_required"] = out["mlcheck_all_jev_mentioned"]
    # counted WITHIN the silent ads, not pool-wide: a pool-wide count answers a
    # different question and would read as if it were this one.
    _col = "n_jobs_ds_silent" if "n_jobs_ds_silent" in mp.columns else "n_jobs"
    ex = mp[mp.phrase.str.contains("scikit|sklearn|pytorch|tensorflow|xgboost|lightgbm|keras|random forest|"
                                   "gradient boost|clustering|classification|regression|predictive model|"
                                   "supervised|feature engineering|model training|model development|mlflow",
                                   case=False)].nlargest(10, _col)
    PRETTY = {"predictive modeling": "predictive modelling", "mlflow": "MLflow", "pytorch": "PyTorch",
              "tensorflow": "TensorFlow"}
    # "predictive modeling" and "predictive modelling" are two phrases in the
    # extraction and one thing on the page: the list printed it twice (9 and 4).
    # The spellings are merged under one name and the larger count kept — the
    # two cannot be summed, because one ad may use both.
    _seen: dict[str, int] = {}
    for r in ex.itertuples():
        _nm = PRETTY.get(r.phrase, r.phrase).replace("modeling", "modelling")
        _seen[_nm] = max(_seen.get(_nm, 0), int(getattr(r, _col)))
    out["mlx_silent_examples"] = ", ".join(f"{k} ({v} ads)" if i == 0 else f"{k} ({v})"
                                           for i, (k, v) in enumerate(_seen.items()))
    top_other = mp.nlargest(7, _col).phrase.tolist()
    out["mlx_silent_other_asks"] = ", ".join({"sql": "SQL", "python": "Python", "r": "R",
                                              "a/b testing": "A/B testing"}.get(x, x) for x in top_other)

# ── seniority: the sample-wide split, and the families at the extremes ──────
# Added 2026-10-13, when the judge's seniority answer was first carried into the
# published CSV. Every figure the page quotes about seniority is defined here;
# the chart (build_seniority.py) derives its own from the same column.
if "seniority" in df.columns:
    SEN_ORDER = ["entry", "mid", "senior", "staff_principal", "leadership"]
    sen = df["seniority"].dropna()
    share = sen.value_counts(normalize=True)
    for lv in SEN_ORDER:
        out[f"sen_pct_{lv}"] = f"{100 * share.get(lv, 0.0):.0f}"
        out[f"sen_n_{lv}"] = f"{int((sen == lv).sum()):,}"
    out["sen_n_judged"] = f"{len(sen):,}"
    SENIOR_PLUS = ["senior", "staff_principal", "leadership"]
    out["sen_pct_senior_plus"] = f"{100 * share.reindex(SENIOR_PLUS).fillna(0).sum():.0f}"
    out["sen_pct_entry_mid"] = f"{100 * share.reindex(['entry', 'mid']).fillna(0).sum():.0f}"
    # Per-family senior-and-above, so the page can name the extremes without
    # typing either the family or its number.
    byfam = (df.assign(sp=df["seniority"].isin(SENIOR_PLUS))
               .groupby("family")["sp"].mean().mul(100).sort_values())
    out["sen_most_senior_family"] = byfam.index[-1]
    out["sen_most_senior_pct"] = f"{byfam.iloc[-1]:.0f}"
    out["sen_least_senior_family"] = byfam.index[0]
    out["sen_least_senior_pct"] = f"{byfam.iloc[0]:.0f}"
    # The spread is the difference of the two ROUNDED figures printed beside it,
    # so a reader who subtracts them gets the number the page states (it read
    # "41% to 77% — a spread of 37 points").
    out["sen_family_spread"] = f"{round(byfam.iloc[-1]) - round(byfam.iloc[0])}"
    # Which titles sit at each end, named from the data: the page said "the
    # newer engineering titles skew senior; the analyst and researcher titles
    # carry what junior hiring there is", which named no title and was wrong
    # about Research Scientist.
    _join = lambda xs: xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]
    out["sen_top3_families"] = _join(list(byfam.index[::-1][:3]))
    out["sen_bottom2_families"] = _join(list(byfam.index[:2]))
    out["sen_n_majority_senior"] = int((byfam >= 50).sum())
    # Entry-level is the figure a reader is most likely to want on its own.
    ent = (df.assign(e=df["seniority"].eq("entry")).groupby("family")["e"].mean().mul(100)
             .sort_values())
    out["sen_most_entry_family"] = ent.index[-1]
    out["sen_most_entry_pct"] = f"{ent.iloc[-1]:.0f}"

# ── seniority as a confound, and what actually tracks level ─────────────────
# The question seniority could have been an RQ for: is the gap between the two
# headline titles really a seniority gap? Computed within each level so the page
# can answer it without typing a number. Added 2026-10-13.
if "seniority" in df.columns and {"Data Scientist", "AI Engineer"} <= set(df["family"]):
    SEN_MID = ["mid", "senior", "staff_principal"]
    STATS = [c for c in REQ if c == "req_statistics"]
    if STATS:
        col = STATS[0]
        gaps = {}
        for lv in SEN_MID:
            d = df[df["seniority"] == lv]
            a = d[d["family"] == "Data Scientist"][col].mean() * 100
            b = d[d["family"] == "AI Engineer"][col].mean() * 100
            if pd.notna(a) and pd.notna(b):
                gaps[lv] = (a, b, a - b)
                out[f"sen_stats_ds_{lv}"] = f"{a:.0f}"
                out[f"sen_stats_aie_{lv}"] = f"{b:.0f}"
                out[f"sen_stats_gap_{lv}"] = f"{a - b:.0f}"
        if gaps:
            g = [v[2] for v in gaps.values()]
            out["sen_stats_gap_min"] = f"{min(g):.0f}"
            out["sen_stats_gap_max"] = f"{max(g):.0f}"
            out["sen_stats_levels"] = str(len(gaps))

    # What actually changes with level: the skill whose required-rate climbs most
    # from entry to leadership, and the one that moves least. Both derived, so the
    # page cannot claim "only mentoring tracks level" if that stops being true.
    lo, hi = df[df["seniority"] == "entry"], df[df["seniority"] == "leadership"]
    if len(lo) >= 30 and len(hi) >= 30:
        climb = ((hi[REQ].mean() - lo[REQ].mean()) * 100).sort_values()
        top = climb.index[-1]
        out["sen_climb_skill"] = sentence(LABEL.get(top[4:], top[4:].replace("_", " ")))
        out["sen_climb_skill_cap"] = LABEL.get(top[4:], top[4:].replace("_", " "))
        # The runners-up, so "responsibility, not tooling" is shown, not asserted.
        _nx = climb.iloc[-4:-1][::-1]
        out["sen_climb_next"] = ", ".join(
            f"{sentence(LABEL.get(c[4:], c[4:]))} ({v:.0f} points)" if i == 0
            else f"{sentence(LABEL.get(c[4:], c[4:]))} ({v:.0f})" for i, (c, v) in enumerate(_nx.items()))
        out["sen_climb_ratio"] = f"{climb.iloc[-1] / climb.iloc[-2]:.0f}"
        out["sen_climb_entry"] = f"{lo[top].mean() * 100:.0f}"
        out["sen_climb_leadership"] = f"{hi[top].mean() * 100:.0f}"
        out["sen_climb_points"] = f"{climb.iloc[-1]:.0f}"
        # The reference technical skill: Python, which should NOT track level.
        if "req_python" in REQ:
            out["sen_python_entry"] = f"{lo['req_python'].mean() * 100:.0f}"
            out["sen_python_leadership"] = f"{hi['req_python'].mean() * 100:.0f}"

# ── which title families are over-weighted to the end of the window ─────────
# A family admitted to the crawler's title rules late is collected for less of
# the window, so its share is a floor. First-appearance month CANNOT detect this:
# a backfill from another source carries older posted dates, and on 2026-10-13
# every family's first month read as the sample's first month. What does show it
# is concentration in the final month against the sample's own rate.
LAST = df["month"].max()
_base = (df["month"] == LAST).mean()
_conc = df.assign(f=df["month"] == LAST).groupby("family")["f"].mean() / _base
late = sorted(_conc[_conc >= 1.4].index)
out["n_late_families"] = len(late)
out["late_families"] = (" and ".join(late) if len(late) < 3
                        else ", ".join(late[:-1]) + " and " + late[-1]) or "none"
out["late_final_month_pct"] = f"{100 * _conc.max() * _base:.0f}" if len(late) else "0"
out["sample_final_month_pct"] = f"{100 * _base:.0f}"
out["sample_first_month"] = df["month"].min()

# ── added at the December refresh (2026-12-19) ──────────────────────────────
# Each replaces a sentence the refreshed figures made untrue, or one that was
# typed where it should have been computed.
from window import ADMITTED_LATE, before_admission, month_name  # noqa: E402

# "Roughly one in six" judgements reach required — typed, and by now one in five.
out["pct_judgements_required"] = f"{100 * df[REQ].values.mean():.0f}"
# Ads whose region the crawler could not place: kept by its location filter,
# published with a blank in `region`. None in the October snapshot.
out["n_region_unstated"] = f"{int(df['region'].isna().sum()):,}"
# The two additions to the vocabulary since the dated review, by job count.
for _s in ("conversational_ai", "developer_advocacy"):
    if f"req_{_s}" in df.columns:
        out[f"n_req_{_s}"] = f"{int(df[f'req_{_s}'].sum()):,}"
# The second- and third-closest pairs of titles. The page named "Data Engineer
# and Analytics Engineer" as next after the closest; another pair is now nearer.
_rank = sorted(dist.items(), key=lambda kv: kv[1])
for _i, _nm in [(1, "second"), (2, "third")]:
    out[f"{_nm}_pair_a"], out[f"{_nm}_pair_b"] = _rank[_i][0]
    out[f"{_nm}_pair_d"] = f"{_rank[_i][1]:.2f}"
# AI Engineer's nearest neighbour once the small automation family is set aside.
_ai = sorted((v, (a if b == "AI Engineer" else b)) for (a, b), v in dist.items()
             if "AI Engineer" in (a, b) and "AI Automation" not in (a, b))[0]
out["near_ai_engineer_excl_automation"] = _ai[1]
out["near_d_ai_engineer_excl_automation"] = f"{_ai[0]:.2f}"
# What Data Scientist and AI Engineer share beyond the three-way core. The page
# said "nothing"; whether that holds is now read from the data.
_extra = (core["Data Scientist"] & core["AI Engineer"]) - shared
out["core_ds_ai_beyond"] = ("have nothing in common" if not _extra else
                            "share only " + " and ".join(sorted(sentence(LABEL.get(s, s)) for s in _extra)))
# Python against seniority: the page said it "barely moves".
if "seniority" in df.columns:
    _lo, _hi = df[df["seniority"] == "entry"], df[df["seniority"] == "leadership"]
    _dp = 100 * (_hi["req_python"].mean() - _lo["req_python"].mean())
    out["sen_python_points"] = f"{abs(_dp):.0f}"
    out["sen_python_direction"] = "falls" if _dp < 0 else "rises"
# Families admitted to the crawler's title rules part-way through the window.
for _f, _m in ADMITTED_LATE.items():
    if _f in counts.index:
        _b, _s = before_admission(df, _f)
        out[f"admitted_month_{key(_f)}"] = month_name(_m)
        out[f"before_admission_pct_{key(_f)}"] = f"{100 * _b:.0f}"
        out[f"sample_before_admission_pct_{key(_f)}"] = f"{100 * _s:.0f}"

# ── second December pass (2026-12-19): the prose read against the data ──────
# Sentence starts need the label's own capital.
out["top1_skill_cap"] = LABEL.get(overall.index[0][4:], overall.index[0][4:])
# Every title with its count, largest first. The typed list had fallen out of
# order and left AI Automation out, so it no longer added up to n_ads.
out["families_list"] = ", ".join(f"{f} {n:,}" for f, n in counts.items())
# The rarest titles among those collected for the whole window.
_whole = counts[[f for f in counts.index if f not in ADMITTED_LATE]].sort_values()
out["rarest_a"], out["rarest_b"] = _whole.index[1], _whole.index[0]
out["rarest_a_pct"] = f"{100 * _whole.iloc[1] / len(df):.0f}"
out["rarest_b_pct"] = f"{100 * _whole.iloc[0] / len(df):.0f}"
# The machine-learning cross-check ACROSS ALL ADS. The Method sentence opens
# "across all ads" and then quoted a kappa computed on the data-science ads
# only; it also called 0.37 "moderate", which on the usual Landis & Koch bands
# is "fair". Both the all-ads kappa and the word are computed now.
def _kappa(a, b) -> float:
    po = (a == b).mean()
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return (po - pe) / (1 - pe)


def _kappa_word(k: float) -> str:
    return ("slight" if k <= 0.20 else "fair" if k <= 0.40 else "moderate" if k <= 0.60
            else "substantial" if k <= 0.80 else "almost perfect")


if "names_ml_required" in df.columns:
    _jev = df[[c for c in ("req_classical_ml", "req_deep_learning") if c in df]].max(axis=1)
    _k = _kappa(_jev, df.names_ml_required)
    out["mlcheck_kappa_all"] = f"{_k:.2f}"
    out["mlcheck_kappa_all_word"] = _kappa_word(_k)
    out["mlcheck_all_haiku_required"] = f"{100 * df.names_ml_required.mean():.0f}"
    out["mlx_kappa_word"] = _kappa_word(float(out["mlx_kappa"]))
# "Data Scientist leads none of them": a phrase rather than a typed claim, so
# it changes if a later pool gives Data Scientist a region.
_nds = int(out.get("c26_n_regions_led_by_data_scientist", "0"))
out["c26_ds_leads"] = ("Data Scientist is the largest title in none of them" if _nds == 0
                       else f"Data Scientist is the largest title in {_nds} of them")
# The title that links Data Scientist and AI Engineer by the shortest two steps.
_via = min((dist[tuple(sorted(("Data Scientist", f)))] + dist[tuple(sorted(("AI Engineer", f)))], f)
           for f in fams if f not in ("Data Scientist", "AI Engineer", "AI Automation"))
out["ds_ai_bridge"] = _via[1]
out["ds_ai_bridge_d_ds"] = out[f"d_{key(min('Data Scientist', _via[1]))}__{key(max('Data Scientist', _via[1]))}"]
out["ds_ai_bridge_d_ai"] = out[f"d_{key(min('AI Engineer', _via[1]))}__{key(max('AI Engineer', _via[1]))}"]
# Data Engineer and Analytics Engineer: the nearest title outside the pair.
def _nearest_outside(f: str, pair: tuple[str, str]) -> tuple[float, str]:
    return min((v, (a if b == f else b)) for (a, b), v in dist.items()
               if f in (a, b) and not {a, b} <= set(pair))


_p = ("Analytics Engineer", "Data Engineer")
_na, _nb = _nearest_outside(_p[0], _p), _nearest_outside(_p[1], _p)
out["de_ae_outside"] = (
    f"For both, the nearest title outside the pair is {_na[1]} ({_na[0]:.2f} and {_nb[0]:.2f})"
    if _na[1] == _nb[1] else
    f"Outside the pair, Analytics Engineer is nearest {_na[1]} ({_na[0]:.2f}) and Data Engineer "
    f"nearest {_nb[1]} ({_nb[0]:.2f})")
# The skill area with the widest Data Scientist / AI Engineer gap, by name.
_gaps = {a: abs(int(out[f"area_{key(a)}_data_scientist"]) - int(out[f"area_{key(a)}_ai_engineer"]))
         for a in AREA if f"area_{key(a)}_data_scientist" in out}
out["widest_area"] = max(_gaps, key=_gaps.get)
# The modelling skill Data Scientist ads require most, to set beside model serving.
_MODELLING = ["classical_ml", "deep_learning", "nlp", "computer_vision", "llm_apps", "agents", "rag",
              "fine_tuning", "conversational_ai", "forecasting", "recsys_ranking", "time_series"]
_dsm = rate.loc["Data Scientist", [f"req_{m}" for m in _MODELLING if f"req_{m}" in rate.columns]]
out["ds_top_modelling_skill"] = sentence(LABEL[_dsm.idxmax()[4:]])
out["ds_top_modelling_pct"] = f"{_dsm.max():.0f}"

block = "jobskills:\n" + "".join(f"  {k}: \"{v}\"\n" for k, v in out.items())
vp = WWW / "_variables.yml"
keep = [l for l in vp.read_text().splitlines() if not l.startswith("jobskills:") and not l.startswith("  ")] if vp.exists() else []
vp.write_text("\n".join([l for l in keep if l.strip()] + [block.rstrip()]) + "\n")
print(f"wrote {vp.relative_to(WWW)} — {len(out)} variables, {len(df):,} ads, {len(REQ)} skills, {len(counts)} titles")
print("  closest pair:", out["closest_pair_a"], "/", out["closest_pair_b"], out["closest_pair_d"])

# ── the page's "updated" date ────────────────────────────────────────────────
# Quarto cannot expand `{{< var >}}` in YAML front matter, so the one date on
# the page could not come from _variables.yml like every other figure, and went
# stale four days running. This script already owns everything generated here,
# so it owns this too: `date` stays the publication date, `date-modified` is
# rewritten on every run, which is every time the figures are regenerated.
ip = HERE / "index.qmd"
src = ip.read_text()
today = dt.date.today().isoformat()
if re.search(r"(?m)^date-modified:", src):
    src = re.sub(r"(?m)^date-modified:.*$", f"date-modified: {today}", src, count=1)
else:
    src = re.sub(r"(?m)^(date:.*)$", rf"\1\ndate-modified: {today}", src, count=1)
ip.write_text(src)
print(f"  index.qmd date-modified: {today}")

# ── the front-matter count, which the guard below cannot see ────────────────
# `subtitle:` is in SKIP because YAML front matter cannot expand {{< var >}},
# so its rounded "~3,600 job ads" is the one typed figure on the page. It went
# stale the moment the pool grew from 2,894 to 3,638 (2026-10-13) and nothing
# noticed. Rounding is deliberate — an exact n would go stale weekly — so this
# checks the ROUNDED value still matches, and rewrites it when it does not.
ROUND_TO = 100
_want = f"~{round(len(df) / ROUND_TO) * ROUND_TO:,}"
_sub = re.search(r"(?m)^subtitle: \"Across (~[\d,]+) job ads", src)
if _sub and _sub.group(1) != _want:
    src = src[: _sub.start(1)] + _want + src[_sub.end(1) :]
    ip.write_text(src)
    print(f"  index.qmd subtitle count: {_sub.group(1)} -> {_want}")
elif not _sub:
    print("  WARNING: could not find the subtitle's job-ad count to check")

# ── the guard: no figure may be typed into the page ──────────────────────────
# The rule in this file's docstring used to be enforced by remembering it, and
# it was quietly broken four times. Scan the page for numerals that are not
# inside a `{{< var >}}`, outside the places a number is not a measurement:
# YAML front matter, the iframe's CSS, years, and licence names.
SKIP = re.compile(r"^(date:|date-modified:|<iframe|\s*(title|subtitle):)")
BARE = re.compile(r"\d[\d,.]*\s*%|\b\d{2,}(?:,\d{3})*\b|κ ≈ [\d.]+|\b\d+\.\d+\b")
# The References section is exempt: a citation legitimately carries volume and
# page numbers, issue dates and edition years ("JMLR, 9, 2579-2605"), and none
# of them is a measurement that could go stale. Everything ABOVE it is still
# scanned, which is where the figures live.
strays = []
in_references = False
for n, line in enumerate((HERE / "index.qmd").read_text().splitlines(), 1):
    if line.startswith("## "):
        in_references = line.startswith("## References")
    if in_references or SKIP.match(line):
        continue
    bare = re.sub(r"\{\{<\s*var[^>]*>\}\}", "§", line)
    bare = re.sub(r"https?://\S+", "", bare)          # URLs and DOIs
    bare = re.sub(r"\b(19|20)\d\d\b", "", bare)      # years: context, not data
    bare = re.sub(r"CC BY[A-Z-]*\s*[\d.]+", "", bare)  # licence versions
    if BARE.search(bare):
        strays.append(f"    index.qmd:{n}  {line.strip()[:88]}")
if strays:
    print(f"  WARNING: {len(strays)} hand-typed figure(s) in the page — define them here instead:")
    print("\n".join(strays))
else:
    print("  guard: no hand-typed figures in index.qmd")

