-- Which judge produced the scores, and how far it has got. Feeds
-- data/judge.json, which build_stats.py turns into page variables so the
-- Method section's model version is not typed by hand.
--
-- One row means one instrument across the whole pool, which is what the
-- page's cross-title comparisons rest on. More than one row means the pool
-- is mixed (e.g. the Haiku fallback filled a gap while TypeSafe was out of
-- credits) and the Method section must say so before the page is published.
--
-- 2026-12-19: two rows, jev-1.13.0 and jev-1.14.0, same questions_version.
-- The pool was re-judged on the 46-skill vocabulary from 16 October and the
-- judge's version moved on the 22nd, part-way through. judge.json records
-- both (model / earlier_model) and the Method section declares the mix.
-- judged_from was added to this query then, so the hand-over date is read
-- from the data.
\pset pager off
SELECT model, questions_version, count(*) AS ads_judged,
       min(judged_at)::date AS judged_from, max(judged_at)::date AS judged_through
FROM job_insights
GROUP BY 1, 2
ORDER BY 3 DESC;

-- Mean input tokens per judged ad, for the Method section's cost line
-- (judge.json input_tokens_per_ad_k, in thousands). Added 2026-12-19.
SELECT round(avg(input_tokens)) AS mean_input_tokens FROM job_insights;
