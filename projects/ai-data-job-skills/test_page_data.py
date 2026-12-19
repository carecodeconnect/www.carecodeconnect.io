"""Checks that the published data, the vocabulary and the page agree.

    python3 -m unittest discover -s projects/ai-data-job-skills -p 'test_*.py' -v

Standard library only, so it runs anywhere the repo is checked out — no uv, no
pandas, no network. It is the cheap gate; `verify_against_csv.py` is the deep
one (it recomputes the clustering and needs scipy).

What it guards, and why each exists:

  * the CSV's skill columns are exactly the ids in skills.json — a vocabulary
    change that reaches one file and not the other draws a chart of N bars
    under a sentence saying N+2;
  * the published columns are the agreed public set and nothing else — the
    files must never gain an employer, a link, ad text or anything from the
    crawler that is personal to its owner;
  * every `{{< var jobskills.x >}}` the pages use is defined, and the headline
    figures in `_variables.yml` are what the CSV says — recomputed here without
    build_stats.py, so a stale variables file fails rather than publishes;
  * the rendered page, when present, carries those figures and the new skills.

Added at the December 2026 refresh, when the repo had no test at all.
"""
from __future__ import annotations

import csv
import json
import re
import unittest
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
WWW = HERE.parent.parent
DATA = HERE / "data"
DOCS = WWW / "docs" / "projects" / "ai-data-job-skills"

# The public columns. Adding one is a decision about what is published, so it
# is made here, in review, and not by whatever the export happens to emit.
META = ["job", "title", "family", "role_family", "seniority", "region", "month", "x", "y",
        "mentions_n", "names_ml", "names_ml_tool", "names_ml_required"]
MENTION_BASE = ["phrase", "n_mentions", "n_jobs", "n_required", "mapped_to", "n_jobs_ds_silent"]
SENIORITY = {"entry", "mid", "senior", "staff_principal", "leadership"}
REGIONS = {"Germany", "EU-wide remote", "Worldwide remote", "UK", ""}  # "" = not stated
NEW_SKILLS = {"conversational_ai": "Conversational AI",
              "developer_advocacy": "Developer advocacy & technical writing"}
# Never to appear as a column, whatever the export does.
FORBIDDEN = re.compile(r"company|employer|url|link|description|email|score|match|status|note|"
                       r"applied|user|cv|salary|evidence", re.I)


def key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def pct(x: float) -> str:
    return f"{100 * x:.0f}"


with open(DATA / "ai-data-job-skills.csv", newline="") as fh:
    ROWS = list(csv.DictReader(fh))
COLS = list(ROWS[0].keys())
REQ = [c for c in COLS if c.startswith("req_")]
VOCAB = json.loads((DATA / "skills.json").read_text())
VARS = dict(re.findall(r'^  (\w+): "(.*)"$', (WWW / "_variables.yml").read_text(), re.M))
N = len(ROWS)
MENTIONS = list(csv.DictReader((DATA / "skill-mentions.csv").open(encoding="utf-8")))


class Vocabulary(unittest.TestCase):
    def test_csv_skill_columns_match_skills_json(self):
        self.assertEqual(sorted(c[4:] for c in REQ), sorted(v["id"] for v in VOCAB))

    def test_no_duplicate_skill_ids(self):
        ids = [v["id"] for v in VOCAB]
        self.assertEqual(len(ids), len(set(ids)))

    def test_every_skill_has_label_and_area(self):
        for v in VOCAB:
            self.assertEqual(set(v), {"id", "label", "category", "area"}, v)
            self.assertTrue(v["label"].strip() and v["area"].strip(), v)

    def test_new_skills_are_present_and_labelled(self):
        label = {v["id"]: v["label"] for v in VOCAB}
        for sid, want in NEW_SKILLS.items():
            self.assertEqual(label.get(sid), want)
            self.assertIn(f"req_{sid}", REQ)
            self.assertGreater(sum(int(r[f"req_{sid}"]) for r in ROWS), 0, f"{sid} is never required")

    def test_new_skills_are_in_the_hand_listed_groupings(self):
        # The groupings typed into the build scripts do not follow skills.json,
        # so a skill added upstream is silently left out of them.
        stats = (HERE / "build_stats.py").read_text()
        for name in ("GENAI", "LLMSTACK", "CALL_S", "AIML"):
            body = re.search(rf"^{name} = \[(.*?)\]", stats, re.M | re.S).group(1)
            self.assertIn('"conversational_ai"', body, name)
        for f in ("build_titles.py", "build_titleplots.py"):
            body = re.search(r"^CALL = \[(.*?)\]", (HERE / f).read_text(), re.M | re.S).group(1)
            self.assertIn('"conversational_ai"', body, f)
        self.assertIn('"developer_advocacy"', stats)


class PublishedColumns(unittest.TestCase):
    def test_csv_columns_are_the_public_set(self):
        self.assertEqual(COLS[:len(META)], META)
        self.assertEqual(COLS[len(META):], REQ, "only req_* columns may follow the metadata")

    def test_nothing_private_or_identifying(self):
        with open(DATA / "skill-mentions.csv", newline="") as fh:
            mcols = next(csv.reader(fh))
        for c in COLS + mcols:
            if c.startswith("req_") or c in ("n_required", "names_ml_required"):
                continue
            self.assertIsNone(FORBIDDEN.search(c), f"column {c!r} looks private or identifying")

    def test_mentions_columns_and_mapping(self):
        ids = {v["id"] for v in VOCAB}
        fams = sorted({r["family"] for r in ROWS})
        with open(DATA / "skill-mentions.csv", newline="") as fh:
            rd = csv.DictReader(fh)
            self.assertEqual(rd.fieldnames, MENTION_BASE + [f"n_jobs_{key(f)}" for f in fams])
            for r in rd:
                self.assertIn(r["mapped_to"], ids | {""}, r["phrase"])

    def test_values_are_in_their_categories(self):
        for r in ROWS:
            self.assertIn(r["seniority"], SENIORITY)
            self.assertIn(r["region"], REGIONS)
            self.assertRegex(r["month"], r"^20\d\d-(0[1-9]|1[0-2])$")
            self.assertTrue(r["title"].strip() and r["family"].strip())
            for c in REQ:
                self.assertIn(r[c], ("0", "1"))
        self.assertEqual([r["job"] for r in ROWS], [str(i) for i in range(1, N + 1)],
                         "`job` must be a running number, never a database id")

    def test_no_links_or_addresses_in_titles(self):
        for r in ROWS:
            self.assertIsNone(re.search(r"https?://|www\.|@\w+\.\w", r["title"]), r["title"])


class PageMatchesData(unittest.TestCase):
    def v(self, name: str) -> str:
        self.assertIn(name, VARS, f"jobskills.{name} is not defined in _variables.yml")
        return VARS[name]

    def test_every_variable_the_pages_use_is_defined(self):
        used = set()
        for f in [HERE / "index.qmd", HERE / "_titles-deepdive.qmd", HERE / "_titles-diagram.qmd",
                  WWW / "projects.qmd"]:
            used |= set(re.findall(r"\{\{<\s*var\s+jobskills\.(\w+)\s*>\}\}", f.read_text()))
        self.assertGreater(len(used), 100)
        self.assertEqual(sorted(used - set(VARS)), [])

    def test_headline_counts(self):
        months = sorted({r["month"] for r in ROWS})
        self.assertEqual(self.v("n_ads"), f"{N:,}")
        self.assertEqual(self.v("n_skills"), str(len(REQ)))
        self.assertEqual(self.v("n_titles"), str(len({r["family"] for r in ROWS})))
        self.assertEqual(self.v("n_areas"), str(len({v["area"] for v in VOCAB})))
        self.assertEqual(self.v("months"), f"{months[0]} to {months[-1]}")
        self.assertEqual(self.v("n_region_unstated"), f"{sum(r['region'] == '' for r in ROWS):,}")

    def test_title_counts_and_shares(self):
        for fam, n in Counter(r["family"] for r in ROWS).items():
            self.assertEqual(self.v(f"n_{key(fam)}"), f"{n:,}", fam)
            self.assertEqual(self.v(f"pct_{key(fam)}"), pct(n / N), fam)

    def test_every_skill_share(self):
        share = {c: sum(int(r[c]) for r in ROWS) / N for c in REQ}
        for c, s in share.items():
            self.assertEqual(self.v(f"all_{c[4:]}"), pct(s), c)
        label = {v["id"]: v["label"] for v in VOCAB}
        ranked = sorted(share.items(), key=lambda kv: -kv[1])
        for i in (1, 2, 3):
            self.assertEqual(self.v(f"top{i}_pct"), pct(ranked[i - 1][1]))
            self.assertEqual(self.v(f"top{i}_skill").lower(), label[ranked[i - 1][0][4:]].lower())
        for sid in NEW_SKILLS:
            self.assertEqual(self.v(f"n_req_{sid}"), f"{sum(int(r['req_' + sid]) for r in ROWS):,}")

    def test_skill_share_within_the_headline_titles(self):
        for fam in ("Data Scientist", "AI Engineer"):
            rows = [r for r in ROWS if r["family"] == fam]
            for c in ("req_statistics", "req_python", "req_conversational_ai"):
                self.assertEqual(self.v(f"{key(fam)}_{c[4:]}"),
                                 pct(sum(int(r[c]) for r in rows) / len(rows)), (fam, c))

    def test_seniority_shares(self):
        n = Counter(r["seniority"] for r in ROWS)
        for lv in SENIORITY:
            self.assertEqual(self.v(f"sen_n_{lv}"), f"{n[lv]:,}")
            self.assertEqual(self.v(f"sen_pct_{lv}"), pct(n[lv] / N))

    def test_judge_mix_is_declared_and_adds_up(self):
        judge = json.loads((DATA / "judge.json").read_text())
        split = judge["pool_ads_version"] + judge["pool_ads_earlier_version"]
        self.assertEqual(split, N, "the judge-version split must cover exactly the published ads")
        self.assertNotEqual(judge["version"], judge["earlier_version"])
        page = (HERE / "index.qmd").read_text()
        for name in ("judge_version", "judge_earlier_version", "judge_pool_ads_version",
                     "judge_pool_ads_earlier_version", "judge_version_changed_on"):
            self.assertIn(f"jobskills.{name} ", page, f"the Method section must declare {name}")
            self.v(name)

    def test_front_matter_count_is_the_rounded_n(self):
        sub = re.search(r'(?m)^subtitle: "Across (~[\d,]+) job ads', (HERE / "index.qmd").read_text())
        self.assertEqual(sub.group(1), f"~{round(N / 100) * 100:,}")

    def test_claims_the_prose_makes_in_words(self):
        # Sentences that name a title or a skill rather than quoting a variable.
        self.assertEqual({self.v("closest_pair_a"), self.v("closest_pair_b")},
                         {"AI Automation", "AI Engineer"},
                         "the page says the closest pair is the automation titles and AI Engineer")
        top = Counter(r["family"] for r in ROWS).most_common(1)[0][0]
        self.assertEqual(top, "AI Engineer", 'the summary calls "AI Engineer" the most advertised title')
        self.assertEqual(self.v("top1_skill"), "stakeholder communication")
        self.assertGreater(int(self.v("all_stakeholder_comms")), int(self.v("all_python")))
        self.assertLess(int(self.v("before_admission_pct_ai_automation")),
                        int(self.v("sample_before_admission_pct_ai_automation")),
                        "the page says AI Automation is under-collected before its admission month")

    def test_no_typed_window_left_in_the_figures(self):
        # Six captions carried a typed "Apr–Oct 2026" and went stale together.
        for f in HERE.glob("build_*.py"):
            self.assertIsNone(re.search(r"Apr(–|-|\\u2013)Oct 2026", f.read_text()), f.name)


@unittest.skipUnless((DOCS / "index.html").exists(), "site not rendered")
class ProseClaims(unittest.TestCase):
    """Sentences that make a claim in words, recomputed from the published files.

    Added 2026-12-19 after a read of the page against the refreshed data found
    wording that the figures no longer supported — chiefly "one title per
    region" (no region has a majority title bar one, and Data Scientist leads
    none) — and several typed names that had gone stale. Each test below
    recomputes the fact a sentence rests on, so the sentence cannot outlive it.
    """

    @classmethod
    def setUpClass(cls):
        cls.circ = json.loads((DATA / "circles-2026.json").read_text())
        by_label = {s["label"]: s["id"] for s in VOCAB}
        cls.groups = {}
        for g in ("eng", "data", "inference", "ground"):
            labels = cls.circ[f"members_{g}_all"].split(", ")
            cls.groups[g] = ["req_" + by_label[x] for x in labels]
        cls.fam = Counter(r["family"] for r in ROWS)
        cls.qmd = (HERE / "index.qmd").read_text()

    def v(self, name):
        self.assertIn(name, VARS, f"jobskills.{name} is not in _variables.yml")
        return VARS[name]

    def has(self, row, g):
        return any(row[c] == "1" for c in self.groups[g])

    def regions(self):
        out = {}
        for r in ROWS:
            k = "".join("1" if self.has(r, g) else "0" for g in ("eng", "data", "inference"))
            out.setdefault(k, Counter())[r["family"]] += 1
        return out

    def test_the_groups_cover_the_vocabulary_once(self):
        cols = [c for g in self.groups.values() for c in g]
        self.assertEqual(sorted(cols), sorted(REQ))

    def test_no_region_belongs_to_one_title(self):
        reg = {k: c for k, c in self.regions().items() if k != "000"}
        self.assertEqual(len(reg), int(self.v("c26_n_regions")))
        lead = {k: c.most_common(1)[0] for k, c in reg.items()}
        share = {k: 100 * n / sum(reg[k].values()) for k, (_, n) in lead.items()}
        self.assertEqual(round(min(share.values())), int(self.v("c26_leader_share_min")))
        self.assertEqual(round(max(share.values())), int(self.v("c26_leader_share_max")))
        self.assertLess(max(share.values()), 67, 'the pages say no combination "belongs to" one title')
        leaders = [t for t, _ in lead.values()]
        self.assertEqual(len(set(leaders)), int(self.v("c26_n_leading_titles")))
        n_ds = leaders.count("Data Scientist")
        self.assertEqual(n_ds, int(self.v("c26_n_regions_led_by_data_scientist")))
        self.assertIn("none" if n_ds == 0 else str(n_ds), self.v("c26_ds_leads"))
        (a, na), (b, nb) = reg["111"].most_common(2)
        tot = sum(reg["111"].values())
        self.assertEqual((a, pct(na / tot)), (self.v("c26_centre_title"), self.v("c26_centre_title_pct")))
        self.assertEqual((b, pct(nb / tot)),
                         (self.v("c26_centre_second_title"), self.v("c26_centre_second_title_pct")))
        t, n = lead["011"]
        self.assertEqual((t, pct(n / sum(reg["011"].values()))),
                         (self.v("c26_data_inference_title"), self.v("c26_data_inference_title_pct")))
        self.assertEqual(share["011"], max(share.values()),
                         'the page calls data-and-inference "the nearest thing to ownership"')

    def test_regions_table_is_generated_and_included(self):
        table = (HERE / "_regions-table.qmd").read_text()
        self.assertIn("{{< include _regions-table.qmd >}}", self.qmd)
        for k, c in self.regions().items():
            t, n = c.most_common(1)[0]
            self.assertRegex(table, rf"\| {re.escape(t)} \| {pct(n / sum(c.values()))}% \|")

    def test_old_wording_is_gone(self):
        both = self.qmd + (WWW / "projects.qmd").read_text()
        for stale in ("One title per region", "one title per region", "belongs to a different title",
                      "advertised under a different title", "backfill from a second source",
                      "asked the same question independently", "not asking for more tools"):
            self.assertNotIn(stale, both)

    def test_communication_is_required_in_every_region_and_title(self):
        reg = {}
        for r in ROWS:
            k = "".join("1" if self.has(r, g) else "0" for g in ("eng", "data", "inference"))
            reg.setdefault(k, []).append(self.has(r, "ground"))
        lo = min(100 * sum(v) / len(v) for k, v in reg.items() if k != "000")
        self.assertEqual(round(lo), int(self.v("c26_ground_min_region")))
        self.assertGreater(lo, 50)
        by_t = {}
        for r in ROWS:
            by_t.setdefault(r["family"], []).append(self.has(r, "ground"))
        lo_t = min(100 * sum(v) / len(v) for v in by_t.values())
        self.assertEqual(round(lo_t), int(self.v("c26_ground_min_title")))
        self.assertGreater(lo_t, 50)

    def test_family_list_is_complete_and_adds_up(self):
        parts = dict(re.match(r"(.+) ([\d,]+)$", x).groups() for x in self.v("families_list").split(", "))
        self.assertEqual({k: int(n.replace(",", "")) for k, n in parts.items()}, dict(self.fam))
        self.assertEqual(sum(self.fam.values()), N)

    def test_rarest_titles_exclude_the_late_admitted_one(self):
        late = {f for f in self.fam if f"admitted_month_{key(f)}" in VARS}
        self.assertIn("AI Automation", late)
        order = sorted((f for f in self.fam if f not in late), key=lambda f: self.fam[f])
        self.assertEqual(set(order[:2]), {self.v("rarest_a"), self.v("rarest_b")})
        self.assertIn("Among the titles collected for the whole window", self.qmd)

    def test_seniority_sentences(self):
        sp = {}
        for r in ROWS:
            sp.setdefault(r["family"], []).append(r["seniority"] in ("senior", "staff_principal", "leadership"))
        rate = {f: 100 * sum(v) / len(v) for f, v in sp.items()}
        order = sorted(rate, key=rate.get)
        self.assertEqual(int(self.v("sen_family_spread")), round(rate[order[-1]]) - round(rate[order[0]]),
                         "the spread must be the difference of the two rounded ends printed beside it")
        majority = [f for f in order if rate[f] >= 50]
        self.assertEqual(len(majority), int(self.v("sen_n_majority_senior")))
        # "the exceptions are A and B" is only the bottom two while exactly two fall short
        self.assertEqual(len(rate) - len(majority), 2)
        self.assertEqual(set(re.split(", | and ", self.v("sen_bottom2_families"))), set(order[:2]))
        self.assertEqual(set(re.split(", | and ", self.v("sen_top3_families"))), set(order[-3:]))

    def test_what_climbs_with_level(self):
        lo = [r for r in ROWS if r["seniority"] == "entry"]
        hi = [r for r in ROWS if r["seniority"] == "leadership"]
        climb = {c: 100 * (sum(r[c] == "1" for r in hi) / len(hi) - sum(r[c] == "1" for r in lo) / len(lo))
                 for c in REQ}
        order = sorted(climb, key=climb.get, reverse=True)
        self.assertEqual(order[0], "req_mentoring_leadership")
        self.assertEqual(self.v("sen_climb_skill_cap").lower(), self.v("sen_climb_skill").lower())
        self.assertEqual(re.findall(r"\d+", self.v("sen_climb_next")), [pct(climb[c] / 100) for c in order[1:4]])
        self.assertLess(climb["req_python"], 0, "the page says Python falls from entry to leadership")

    def test_top_skills_and_sentence_openers(self):
        share = {c: sum(r[c] == "1" for r in ROWS) / N for c in REQ}
        top = sorted(share, key=share.get, reverse=True)[:3]
        self.assertEqual([pct(share[c]) for c in top],
                         [self.v("top1_pct"), self.v("top2_pct"), self.v("top3_pct")])
        self.assertEqual(top[0], "req_stakeholder_comms")
        self.assertTrue(self.v("top1_skill_cap")[0].isupper())
        # a sentence must not open on a lower-case skill name
        for name in ("top1_skill", "sen_climb_skill"):
            self.assertNotRegex(self.qmd, r"(\*\* |\. |^- |^)\{\{< var jobskills\.%s >\}\} (is|leads)" % name)

    def test_second_pass_agreement_word_matches_kappa(self):
        def kappa(rows):
            a = [r["req_classical_ml"] == "1" or r["req_deep_learning"] == "1" for r in rows]
            b = [r["names_ml_required"] == "1" for r in rows]
            n = len(rows)
            po = sum(x == y for x, y in zip(a, b)) / n
            pa, pb = sum(a) / n, sum(b) / n
            pe = pa * pb + (1 - pa) * (1 - pb)
            return (po - pe) / (1 - pe)

        def word(k):
            return ("slight" if k <= 0.20 else "fair" if k <= 0.40 else "moderate" if k <= 0.60
                    else "substantial" if k <= 0.80 else "almost perfect")
        k_all = kappa(ROWS)
        k_ds = kappa([r for r in ROWS if r["role_family"] == "data_scientist"])
        self.assertEqual(f"{k_all:.2f}", self.v("mlcheck_kappa_all"))
        self.assertEqual(word(k_all), self.v("mlcheck_kappa_all_word"))
        self.assertEqual(f"{k_ds:.2f}", self.v("mlx_kappa"))
        self.assertEqual(pct(sum(r["names_ml_required"] == "1" for r in ROWS) / N),
                         self.v("mlcheck_all_haiku_required"))
        self.assertEqual(pct(sum(r["names_ml"] == "1" for r in ROWS) / N), self.v("mlcheck_all_haiku_named"))
        # the page must not call agreement "moderate" in typed words
        self.assertNotRegex(self.qmd, r"agrees? moderately|is moderate \(")

    def test_alias_examples_are_real_mappings(self):
        m = {r["phrase"]: r["mapped_to"] for r in MENTIONS}
        for phrase, skill, word_on_page in (("postgresql", "sql", '"PostgreSQL" to SQL'),
                                            ("kubernetes", "containers", '"Kubernetes" to containers'),
                                            ("rlhf", "fine_tuning", '"RLHF" to fine-tuning')):
            self.assertEqual(m.get(phrase), skill)
            self.assertIn(word_on_page, self.qmd)

    def test_new_skill_sentences(self):
        conv = Counter(r["family"] for r in ROWS if r["req_conversational_ai"] == "1")
        self.assertGreater(conv["AI Engineer"], sum(conv.values()) / 2,
                           'the page says "most of them" are AI Engineer ads')
        adv = {f: sum(r["req_developer_advocacy"] == "1" for r in ROWS if r["family"] == f) / n
               for f, n in self.fam.items()}
        self.assertEqual(max(adv, key=adv.get), "Forward Deployed")

    def test_distance_sentences(self):
        d = {}
        for k, val in VARS.items():
            m = re.match(r"d_(\w+?)__(\w+)$", k)
            if m:
                d[frozenset(m.groups())] = float(val)
        ds, ai = "data_scientist", "ai_engineer"
        others = {x for pair in d for x in pair} - {ds, ai}
        via = min(others, key=lambda f: d[frozenset((ds, f))] + d[frozenset((ai, f))])
        self.assertEqual(key(self.v("ds_ai_bridge")), via)
        self.assertGreater(d[frozenset((ds, ai))], d[frozenset((ds, "data_analyst"))])
        self.assertGreater(d[frozenset((ai, "data_engineer"))], d[frozenset((ai, ds))])
        pair = {"data_engineer", "analytics_engineer"}
        for f in pair:
            near = min(others | {ds, ai} - pair - {f}, key=lambda g: d[frozenset((f, g))] if g not in pair else 9)
            self.assertIn(near.replace("_", " "), self.v("de_ae_outside").lower())

    def test_area_sentences(self):
        self.assertEqual(self.v("widest_area"), "Statistics & experimentation")
        self.assertLessEqual(abs(int(self.v("area_machine_learning_data_scientist"))
                                 - int(self.v("area_machine_learning_ai_engineer"))), 3,
                             'the page calls machine learning "nearly even"')
        self.assertLess(int(self.v("ds_top_modelling_pct")), int(self.v("data_scientist_model_serving")))

    def test_build_or_call_sentence(self):
        deep = (HERE / "_titles-deepdive.qmd").read_text()
        call = [int(x) for x in re.findall(r"build or train a model, (\d+)% call one", deep)]
        self.assertEqual(len(call), len(self.fam))
        if "the three newest titles" in deep:
            self.assertGreater(min(call[-3:]), max(call[:-3]))
        self.assertNotIn("the older the title", deep)

    def test_entry_level_sentence(self):
        ent = {f: sum(r["seniority"] == "entry" for r in ROWS if r["family"] == f) for f in self.fam}
        self.assertTrue(all(ent.values()), "the page says entry-level ads appear across every title")
        rate = sorted((100 * ent[f] / self.fam[f], f) for f in ent)
        self.assertEqual(rate[-1][1], self.v("sen_most_entry_family"))
        self.assertGreater(rate[-1][0], 2 * rate[-2][0], '"the one title that advertises it at any scale"')


class RenderedPage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.html = (DOCS / "index.html").read_text()
        cls.text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", cls.html))

    def test_no_unresolved_variables(self):
        self.assertNotIn("{{<", self.html)
        self.assertNotIn("?var:", self.html)

    def test_headline_figures_are_on_the_page(self):
        for name in ("n_ads", "months", "judge_version", "judge_earlier_version"):
            self.assertIn(VARS[name], self.text, name)
        self.assertIn(f"{VARS['n_skills']} tracked skills", self.text)
        self.assertIn(f"~{round(N / 100) * 100:,} job ads", self.text)

    def test_new_skills_are_on_the_page(self):
        self.assertIn("conversational AI", self.text)
        self.assertIn("developer advocacy", self.text)

    def test_published_copies_are_the_source_files(self):
        for name in ("ai-data-job-skills.csv", "skill-mentions.csv", "skills.json"):
            self.assertEqual((DOCS / "data" / name).read_bytes(), (DATA / name).read_bytes(), name)

    def test_every_image_the_page_uses_was_published(self):
        for src in re.findall(r'<img[^>]+src="([^"]+)"', self.html):
            if not src.startswith(("http", "data:", "/")):
                self.assertTrue((DOCS / src).exists(), src)
        self.assertTrue((DOCS / "cluster.html").exists())

    def test_interactive_map_carries_the_new_skill(self):
        self.assertIn("Conversational AI", (DOCS / "cluster.html").read_text())


if __name__ == "__main__":
    unittest.main()
