"""One typeface for the plotnine figures, whichever machine draws them.

The committed charts were drawn in a Helvetica-metric face. Redrawn on the Pi
at the December 2026 refresh they came out in DejaVu Sans, matplotlib's
fallback, which is about a seventh wider — and with the longest skill label
now "Developer advocacy & technical writing" the titles and captions ran off
the right edge. Picking the face here, from what is installed, keeps the
figures the same width everywhere; the last resort is still DejaVu.
"""
from matplotlib import font_manager

_HAVE = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((n for n in ("Helvetica", "Arial", "Liberation Sans", "Nimbus Sans") if n in _HAVE),
            "DejaVu Sans")
