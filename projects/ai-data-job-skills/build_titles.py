#!/usr/bin/env -S uv run --quiet
# /// script
# requires-python = ">=3.11"
# dependencies = ["pandas>=2.2", "numpy>=1.26"]
# ///
"""Generates `_titles-deepdive.qmd`: one section per job-title family, in the
approximate order the title entered data/AI hiring.

Everything quantitative here is computed from the published CSV, so the deep
dive cannot drift from the data the page ships. Two things are NOT from the CSV
and are marked as such:

  * the distinctive literal phrases, which come from the open-vocabulary (Haiku)
    pass over the pool — published in `data/skill-mentions.csv`;
  * the short evidence quotes in QUOTES below, selected by hand from the
    evidence sentences that pass stores with each mention (`sql/title-quotes.sql`).
    Fragments only, no employer named — the published CSV deliberately carries no
    ad text and that is not changing (owner, 2026-10-08).

The era given for each title is background, not a measurement: the sample covers
one part of 2026 only and can say nothing about when a title appeared.
"""
from pathlib import Path
import json
import re

import numpy as np
import pandas as pd

from window import ADMITTED_LATE, before_admission, month_name

HERE = Path(__file__).resolve().parent
df = pd.read_csv(HERE / "data" / "ai-data-job-skills.csv")
N = len(df)
REQ = [c for c in df.columns if c.startswith("req_")]
# The open-vocabulary phrases now come from the published skill-mentions.csv, not
# from a separate JSON: one source of truth, and the JSON had gone stale within a
# week of being written. "Over-represented" = the title's share of ads using the
# phrase, against the share across all ads.
_MP = pd.read_csv(HERE / "data" / "skill-mentions.csv", keep_default_na=False)
_FCOL = {f: "n_jobs_" + re.sub(r"[^a-z0-9]+", "_", f.lower()).strip("_")
         for f in df["family"].unique()}


def phrases_for(fam, n_fam, limit=5):
    col = _FCOL.get(fam)
    if col not in _MP.columns:
        return []
    m = _MP[_MP[col] > 0].copy()
    m["share"] = 100 * m[col] / n_fam
    m["base"] = 100 * m["n_jobs"] / N
    # Rank by over-representation, not raw count: the commonest phrases in a title
    # are the commonest everywhere ("statistics", "machine learning") and say
    # nothing about what makes the title different.
    # Both conditions matter. Rank by over-representation alone and you get
    # phrases in 1% of the title's ads; rank by raw count and you get the ones
    # common everywhere. So: present in at least 5% of this title's ads AND at
    # least 1.5x its share across all ads.
    m = m[(m[col] >= 3) & (m["base"] > 0) & (m["share"] >= 5)]
    m["lift"] = m["share"] / m["base"]
    m = m[m["lift"] >= 1.5]
    out = []
    for r in m.nlargest(limit * 5, "lift").itertuples():
        if r.phrase in STOP:
            continue
        out.append({"phrase": r.phrase, "n": int(getattr(r, col)), "share": round(r.share)})
        if len(out) == limit:
            break
    return out


def phrase_count(fam, phrase):
    col = _FCOL.get(fam)
    row = _MP[_MP.phrase == phrase]
    return int(row[col].iloc[0]) if len(row) and col in _MP.columns else None

# "Building or training a model" vs "calling someone else's over an API" — the
# distinction the page needs to make explicit (owner, 2026-10-08).
TRAIN = ["classical_ml", "deep_learning", "fine_tuning", "computer_vision", "recsys_ranking"]
CALL = ["llm_apps", "agents", "rag", "llm_observability", "conversational_ai"]

# Phrases the extraction returns that carry no information about a role.
STOP = {"engineering", "multitasking", "communication", "teamwork", "collaboration",
        "problem solving", "english", "german"}

# Chronology is approximate and from the history of the titles, not from this
# sample. Each entry: (family, era, what the title is and where it came from).
ORDER = [
    ("Quantitative Researcher", "finance, 1980s–1990s",
     "The oldest title here, and the one that got there first. Investment banks and hedge funds were "
     "hiring mathematicians and physicists to price derivatives and find trading signals two decades "
     "before anyone said “data scientist”. Everything the later titles claim as novel — statistics on "
     "large datasets, models in production, money riding on the output — was already the job."),
    ("Data Analyst", "business intelligence, 1990s–2000s",
     "Grew out of business intelligence and reporting. The job was to turn a company’s own operational "
     "data into numbers a manager could act on, and the tooling was the warehouse and the dashboard "
     "rather than the notebook."),
    ("Research Scientist", "industrial labs, long-standing; current AI form from ~2012",
     "The title is far older than data science — industrial research labs have used it for most of a "
     "century — but the version that shows up in this sample is the deep-learning lab role that "
     "followed the 2012 ImageNet result: publish, train large models, push the state of the art."),
    ("Data Scientist", "coined 2008, mainstream from ~2012",
     "Coined in 2008 by D.J. Patil and Jeff Hammerbacher, then leading data at LinkedIn and Facebook, "
     "and made famous by the 2012 *[Harvard Business Review](https://hbr.org/2012/10/data-scientist-the-sexiest-job-of-the-21st-century)* piece. The pitch was a "
     "hybrid: enough statistics to be rigorous, enough code to be self-sufficient, enough business "
     "sense to be listened to."),
    ("Data Engineer", "~2011–2014",
     "Split off from the data scientist once companies discovered that most of the work was moving and "
     "shaping data rather than modelling it. Hadoop, then Spark, then the cloud warehouse made the "
     "pipeline a full-time job."),
    ("ML Engineer", "~2015–2016",
     "Split off from the other side of the data scientist: the half concerned with getting a trained "
     "model to run reliably for real users. The title tracks the arrival of model serving, feature "
     "stores and the tooling that became MLOps."),
    ("Analytics Engineer", "~2018–2019",
     "The newest of the analytics titles, and essentially a dbt-era invention: apply software "
     "engineering practice — version control, tests, modular transformations — to the modelling layer "
     "between the warehouse and the dashboard."),
    ("Forward Deployed", "Palantir-era term, mainstream from ~2023",
     "A solutions-engineering lineage with a newer name. The engineer is embedded with the customer, "
     "building and adapting the product in front of them. The term escaped Palantir and spread as AI "
     "vendors discovered their product needed fitting to each buyer."),
    ("AI Engineer", "~2023",
     "The largest title in the sample, and newer than every title here but one. It arrived with the production LLM "
     "stack — applications, retrieval, agents, evaluation — and it is the one title here defined by "
     "what it builds *with* rather than what it knows."),
    ("AI Automation", "~2024",
     "The newest family here, and the one the crawler began tracking last. The titles are AI, "
     "agentic, intelligent or workflow automation — Engineer, Specialist, Lead or Consultant — and "
     "they describe wiring an LLM into a business process rather than building a model. The QA, "
     "industrial and robotic-process senses of the word are excluded; they are a different job. "
     "**Read its share as a floor, not a measurement:** the crawler only began admitting these "
     "titles in October, part-way through this window, and only began searching sources for them the "
     "day after, so the few ads dated earlier were either caught incidentally or collected later with an older posting date."),
]

# Short evidence fragments, chosen by hand from the stored evidence sentences.
# No employer named; each illustrates a pattern the numbers already establish.
# Short evidence fragments, chosen by hand from the stored evidence sentences
# (sql/title-quotes.sql). No employer named. Each is keyed to the literal phrase
# it illustrates, so the page can state how many other ads in the same title say
# the same thing — a quote without that frequency is just an anecdote (owner,
# 2026-10-08).
# Re-checked against the crawler's stored evidence on 2026-12-19: nine of the
# sixteen fragments chosen in October were no longer in the pool (their ads had
# been removed or re-extracted), so "one of N job ads that ask for ..." pointed
# at an ad the sample no longer held. Those nine were re-picked from current
# evidence for the same title and phrase; the other seven were found unchanged.
# The published files carry no ad text, so this cannot be tested from them —
# re-run the check against the database at each refresh.
QUOTES = {
    "Quantitative Researcher": [("quantitative modeling", "Strong quantitative, modelling, pricing and risk management skills"),
                                ("market microstructure", "Strong understanding of market mechanics and microstructure invariants")],
    "Data Analyst": [("power bi", "data visualisation tools such as Power BI"),
                     ("a/b testing", "A/B testing that directly influence product improvements")],
    "Research Scientist": [("reinforcement learning", "Strong empirical research skills in Reinforcement Learning"),
                           ("deep learning", "state-of-the-art machine learning and deep learning techniques")],
    "Data Scientist": [("causal inference", "Proven experience in experimentation and causal inference"),
                       ("predictive modeling", "Develop, validate, and deploy predictive models")],
    "Data Engineer": [("etl/elt", "Own the design of scalable ETL/ELT pipelines")],
    "ML Engineer": [("model training", "Implement and train state-of-the-art machine learning models"),
                    ("model deployment", "full ML lifecycle, from data to deployment")],
    "Analytics Engineer": [("dbt", "modeled in dbt and orchestrated by Airflow")],
    "Forward Deployed": [("solutions engineering", "experience in solutions engineering, solutions architecture")],
    "AI Engineer": [("rag", "Strong hands-on experience with RAG (Retrieval-Augmented Generation)"),
                    ("agents", "LLM systems in production, including agents, retrieval and evals"),
                    ("fine-tuning", "Exposure to fine-tuning or continuous learning techniques")],
}

NICE = {"nlp": "NLP", "rag": "RAG", "sql": "SQL", "r": "R", "bi_dashboards": "BI dashboards",
        "llm_apps": "LLM applications", "llm_observability": "LLM observability",
        "conversational_ai": "conversational AI",
        "developer_advocacy": "developer advocacy and technical writing",
        "apis_services": "APIs and services", "cicd_testing": "CI/CD and testing",
        "mlops_tooling": "MLOps tooling", "dbt_modelling": "dbt modelling",
        "python": "Python", "quant_research": "quantitative research",
        "stakeholder_comms": "stakeholder communication", "systems_lang": "systems languages",
        "scala_java": "Scala or Java", "typescript": "TypeScript", "spark_distributed": "Spark",
        "pipelines_etl": "data pipelines", "classical_ml": "classical ML",
        "mentoring_leadership": "mentoring and leadership", "customer_facing": "customer-facing work",
        "product_analytics": "product analytics", "computer_vision": "computer vision",
        "recsys_ranking": "recommenders and ranking", "causal_inference": "causal inference",
        "time_series": "time series", "model_serving": "model serving",
        "model_evaluation": "model evaluation", "fine_tuning": "fine-tuning",
        "deep_learning": "deep learning", "software_engineering": "software engineering",
        "data_governance": "data governance", "responsible_ai": "responsible AI"}


def pretty(skill: str) -> str:
    return NICE.get(skill, skill.replace("_", " "))


def pct(x) -> str:
    return f"{100 * x:.0f}"


cent = {f: g[REQ].mean() for f, g in df.groupby("family")}
train_all = df[[f"req_{s}" for s in TRAIN]].sum(axis=1) > 0
call_all = df[[f"req_{s}" for s in CALL]].sum(axis=1) > 0

# How building and calling move with the chronology — stated from the figures.
# The page said "the older the title, the likelier it is to build", which the
# shares do not show (Data Analyst, an old title, builds least but one; ML
# Engineer, a middle one, builds most). What they do show is at the new end.
_bc = {f: (100 * train_all[df.family == f].mean(), 100 * call_all[df.family == f].mean())
       for f, _, _ in ORDER if (df.family == f).any()}
_names = [f for f, _, _ in ORDER if f in _bc]
_by_call = sorted(_names, key=lambda f: -_bc[f][1])
_by_build = sorted(_names, key=lambda f: -_bc[f][0])
_newest3 = _names[-3:]
_list = lambda xs: ", ".join(xs[:-1]) + " and " + xs[-1]
if set(_by_call[:3]) == set(_newest3):
    CHRONO = (f"It follows the chronology at the new end only: the three newest titles — "
              f"{_list(_newest3)} — are the three likeliest to call a model "
              f"({', '.join(pct(_bc[f][1] / 100) + '%' for f in _newest3)}). Building does not fall "
              f"steadily with a title's age: it is highest for {_list(_by_build[:3])} "
              f"({', '.join(pct(_bc[f][0] / 100) + '%' for f in _by_build[:3])}).")
else:
    CHRONO = (f"Calling is highest for {_list(_by_call[:3])}; building is highest for "
              f"{_list(_by_build[:3])}. Neither follows the age of the title step by step.")

lines = ["<!-- GENERATED by build_titles.py — do not edit; edit the script. -->", ""]
add = lines.append

# Derived: "Nine titles" was typed and went stale the day AI Automation arrived.
add(f"{len(ORDER)} titles, in the approximate order each entered data and AI hiring. The dates are "
    "background — this sample runs {{< var jobskills.months >}} and can say nothing about when a "
    "title appeared — but everything after them is measured from the ads.")
# Which families are over-weighted to the end of the window — the only evidence
# that a title was admitted late, since a backfill carries older posted dates and
# makes first-appearance month useless.
BASE_FINAL = (df["month"] == df["month"].max()).mean()
LATE_CONC = (df.assign(f=df["month"] == df["month"].max())
               .groupby("family")["f"].mean() / BASE_FINAL).to_dict()

add("")
add(f"Across the whole sample, **{pct(train_all.mean())}%** of ads require building or training a "
    f"model of some kind and **{pct(call_all.mean())}%** require calling a model someone else trained. "
    f"That split is the thread running through these sections. " + CHRONO)
add("")
add('![](images/build-vs-call.png){fig-alt="Grouped bar chart of the job titles showing the share '
    'of each title\'s ads that require building or training a model versus calling one over an API"}')
add("")

# The chronology mermaid chain was removed 2026-10-13 (owner): the expanders
# below already carry each title in the same order, each with its era, so the
# diagram repeated the list immediately above the list.
add("")
# An introduction to the expanders below, so a reader meets the ordering rule
# before the list rather than inferring it (owner, 2026-10-13). The count and
# the window are computed; the dates are not measured and the sentence says so.
add(f"Each of the {len(ORDER)} titles is below, in broadly chronological order — "
    "approximately when each title began appearing in data and AI hiring, oldest first. "
    "**The dates are background, not measured**: this sample runs {{< var jobskills.months >}} and can say nothing "
    "about when a title appeared. Everything inside each title is measured from the ads. "
    "Open a title to see what its ads require, the phrases they use, and its nearest neighbours "
    f"on the skills map.")
add("")

for i, (fam, era, blurb) in enumerate(ORDER, start=1):
    g = df[df.family == fam]
    rest = df[df.family != fam]
    n = len(g)
    top = g[REQ].mean().sort_values(ascending=False)
    lift = ((g[REQ].mean() + 0.01) / (rest[REQ].mean() + 0.01)).sort_values(ascending=False)
    d = sorted(((o, float(np.linalg.norm(cent[fam] - cent[o]))) for o in cent if o != fam),
               key=lambda kv: kv[1])
    SHIPC = ["model_serving", "mlops_tooling", "containers", "cicd_testing", "cloud",
             "orchestration"]
    MODELC = ["classical_ml", "deep_learning", "nlp", "computer_vision", "llm_apps", "agents",
              "rag", "fine_tuning", "conversational_ai"]
    sh = g[[f"req_{s}" for s in SHIPC if f"req_{s}" in g.columns]].sum(axis=1) > 0
    md = g[[f"req_{s}" for s in MODELC if f"req_{s}" in g.columns]].sum(axis=1) > 0
    tr = g[[f"req_{s}" for s in TRAIN]].sum(axis=1) > 0
    ca = g[[f"req_{s}" for s in CALL]].sum(axis=1) > 0

    # One collapsible per title, the role title as the clickable header (owner,
    # 2026-10-13): ten titles x two figures each is a lot to scroll past when a
    # reader wants one of them. The heading stays a real heading inside the
    # callout, so the anchor still works for cross-links from the diagram.
    add('::: {.callout-note collapse="true" appearance="simple"}')
    add(f"### {i}. {fam} {{#sec-title-{fam.lower().replace(' ', '-')} .unnumbered}}")
    add("")
    # The era is background, so it reads inside the expander rather than in the
    # clickable header (owner, 2026-10-13: "just include the role titles in the
    # clickable headers, not the explainers/dates").
    add(f"*{era} · {n:,} ads, {pct(n / N)}% of the sample*")
    add("")
    add(blurb)
    add("")
    slug = fam.lower().replace(" ", "-")
    add(f"![](images/title-{slug}.png){{fig-alt=\"Bar chart of the skills {fam} ads require most "
        f"often and the skills most over-represented in them, each against the share across all ads\"}}")
    add("")
    # The same chart as "every tracked skill, ranked by demand", but for this
    # title and with the skills held in the OVERALL order, so the reader can
    # compare titles rather than only read one (owner, 2026-10-13). The caution
    # for the small, late-admitted families is on the figure itself.
    add(f"![](images/demand-{slug}.png){{fig-alt=\"Bar chart of every tracked skill for {fam} ads, "
        f"in the overall demand order, so it can be read against the same chart for any other title\"}}")
    if n < 150:
        add("")
        # Two separate cautions, and only one of them is about lateness. An
        # earlier draft asserted both for every small family, which was false
        # for Quantitative Researcher: it is small AND under-represented in the
        # final month (it was never admitted late, it is simply rare).
        # Lateness is read from the recorded admission month where there is one
        # (window.ADMITTED_LATE). The final-month test alone stopped flagging
        # AI Automation once the window ran two months past its admission.
        if fam in ADMITTED_LATE:
            _b, _s = before_admission(df, fam)
            tail = (" On top of that it entered the crawler's title rules in "
                    f"{month_name(ADMITTED_LATE[fam])}, part-way through the window — {pct(_b)}% of "
                    f"its ads are dated before then against {pct(_s)}% for the sample — so a "
                    "difference against another title here may be when the ads were collected "
                    "rather than what the title asks for.")
        else:
          late = LATE_CONC.get(fam, 0) >= 1.4
          tail = (" On top of that it entered the crawler's title rules late — "
                f"{pct(LATE_CONC[fam] * BASE_FINAL)}% of its ads fall in the final month against "
                f"{pct(BASE_FINAL)}% for the sample — so a difference against another title here "
                "may be when the ads were collected rather than what the title asks for."
                if late else
                " It is a rare title in this pool rather than a late-admitted one, so the base is "
                "small but the window is the same as every other title's.")
        add(f"**Read these percentages with caution.** {n:,} job ads is a small base: a single ad "
            f"moves any figure here by about {100 / n:.0f} "
            + ("point." if round(100 / n) == 1 else "points.") + tail)
    # model-and-ship.png deliberately NOT repeated here: it lives in RQ2, beside
    # the Data Scientist claim it supports (owner, 2026-10-13 — "that plot is
    # repeated, remove repetitions"). It covers every title, not just this one,
    # so one copy on the page is right.
    add("")
    add(f"**Take-home.** {pct((sh & md).mean())}% of these ads want both a model and its deployment "
        f"and {pct((~sh & md).mean())}% a model without it; the most distinctive requirement is "
        f"{pretty(lift.index[0][4:])}, and the nearest title is {d[0][0]}.")
    add("")
    add(f"**Nearest neighbour.** {d[0][0]} ({d[0][1]:.2f} apart on the skills map), then {d[1][0]} "
        f"({d[1][1]:.2f}). Furthest: {d[-1][0]} ({d[-1][1]:.2f}).")
    add("")
    add(f"**Build or call.** {pct(tr.mean())}% build or train a model, {pct(ca.mean())}% call one over "
        f"an API, and {pct((ca & ~tr).mean())}% want the API work with no model-building at all.")
    add("")

    ph = phrases_for(fam, n)
    if ph:
        words = ", ".join(f"“{p['phrase']}” ({p['share']}%)" for p in ph)
        add(f"**In the ads' own words.** The phrases most over-represented in this title, read out of "
            f"the ads by a second model that was never shown our skill list, with the share of the "
            f"title's ads using each: {words}.")
        add("")
    for phrase, quote in QUOTES.get(fam, []):
        c = phrase_count(fam, phrase)   # job count within this title
        if c is None:
            raise SystemExit(f"no phrase count for {fam} / {phrase!r} — check skill-mentions.csv")
        add(f"> {quote}")
        add(">")
        add(f"> <small>— one of **{c}** {fam} job ads ({round(100 * c / n)}% of the title) that ask for "
            f"“{phrase}”</small>")
        add("")
    add(":::")
    add("")

# ── the guard: no figure may be TYPED into the generated page ───────────────
# index.qmd has build_stats.py's guard; this file is generated, so the same rule
# has to be enforced on the GENERATOR. A number is legitimate here only if it
# came out of an f-string expression; a literal in emitted prose is a figure
# that will not move when the data does. Mermaid styling (fontSize, spacing) is
# config, not data, so init blocks are exempt.
_NUM = re.compile(r"(?<![\w.])\d[\d,.]*\s*%|(?<![\w.])\b\d{2,}(?:,\d{3})*\b")
_typed = []
for _n, _line in enumerate(Path(__file__).read_text().split("\n"), 1):
    _st = _line.strip()
    if _st.startswith("#") or "add(" not in _line or "%%{init:" in _line or "fig-" in _line:
        continue
    _t = re.sub(r"\{[^{}]*\}", "§", _line)          # f-string expressions are computed
    _t = re.sub(r"\b(19|20)\d\d\b", "", _t)        # years are context
    _t = re.sub(r"\b\d{3,4}s\b", "", _t)           # decades: 1980s
    if _NUM.search(_t):
        _typed.append(f"    build_titles.py:{_n}  {_st[:88]}")
if _typed:
    raise SystemExit("  TYPED FIGURE(S) in the deep-dive generator — compute them instead:\n"
                     + "\n".join(_typed))

out = HERE / "_titles-deepdive.qmd"
out.write_text("\n".join(lines) + "\n")
print(f"wrote {out.name} — {len(ORDER)} titles, {N:,} ads")
for fam, _, _ in ORDER:
    g = df[df.family == fam]
    tr = g[[f"req_{s}" for s in TRAIN]].sum(axis=1) > 0
    ca = g[[f"req_{s}" for s in CALL]].sum(axis=1) > 0
    print(f"   {fam:24s} n={len(g):>4}  build {pct(tr.mean()):>3}%  call {pct(ca.mean()):>3}%")
