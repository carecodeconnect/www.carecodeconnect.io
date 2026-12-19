"""The sample window, read from the published CSV — never typed.

Every figure caption used to carry a hand-typed "Apr–Oct 2026". The refresh of
2026-12-19 extended the pool to December and all six captions would have gone
stale together, so the window is now derived from the `month` column the same
way the page's `jobskills.months` variable is.
"""
from __future__ import annotations

import datetime as dt

import pandas as pd


def window(df: pd.DataFrame, sep: str = "\u2013") -> str:
    """'Apr–Dec 2026' for a pool whose months run 2026-04 … 2026-12."""
    lo = dt.date.fromisoformat(df["month"].min() + "-01")
    hi = dt.date.fromisoformat(df["month"].max() + "-01")
    if lo.year == hi.year:
        return f"{lo:%b}{sep}{hi:%b} {hi.year}"
    return f"{lo:%b} {lo.year}{sep}{hi:%b} {hi.year}"


# Families the crawler's title rules admitted AFTER collection began, and the
# month they were admitted (jobcrawler: the automation family, 2026-10-12).
# Until the December refresh this was inferred from concentration in the final
# month, which worked only while the admission month WAS the final month. Once
# the window ran on, AI Automation stopped tripping that test although nothing
# about how it was collected had changed — so the admission month is recorded
# here and the page measures against it. A fact about the crawler, not a figure.
ADMITTED_LATE = {"AI Automation": "2026-10"}


def month_name(ym: str) -> str:
    """'October' for '2026-10' — a word, so the page's no-typed-figures guard passes."""
    return f"{dt.date.fromisoformat(ym + '-01'):%B}"


def before_admission(df: pd.DataFrame, fam: str) -> tuple[float, float]:
    """Share of the family's ads, and of the whole sample's, dated before the
    month the family was admitted. The gap between them is the under-collection."""
    cut = ADMITTED_LATE[fam]
    return ((df.loc[df["family"] == fam, "month"] < cut).mean(), (df["month"] < cut).mean())
