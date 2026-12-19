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
