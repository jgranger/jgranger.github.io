#!/usr/bin/env python3
"""Build the two article graphics the momoProto page doesn't have.

    python3 writing-src/tools/trend_graphics.py writing-src/<slug>/graphics <stats.json>

"Over time" is drawn from the stats endpoint's monthlyTrend: questions answered
and the agent score, month by month, as two small panels on one row (two
measures, two scales, never one dual axis). "The loop so far" is four tiles
counted from the loop's own tickets and pull requests; LOOP below holds those
counts and where each came from, and has to be recounted by hand until the
stats endpoint serves them.
"""
import html
import json
import os
import sys
from datetime import datetime

# Counted 2026-12-03. Tickets: Shortcut labels askproduct-live-miss and
# askproduct-request-out-of-reach. Pull requests: GitHub labels
# askproduct-test-case and askproduct-fix on tatango/mastra.
LOOP = {
    "asof": "Dec 3, 2026",
    "tiles": [
        ("24", "misses sent to the loop", "each one a ticket"),
        ("20", "test cases merged", "of 22 written from a reviewer's answer"),
        ("0", "fixes merged", "no fix has reached a pull request yet"),
        ("7", "knowledge tickets", "all still open"),
    ],
}

CSS = """<style>
.mg{font-family:var(--ui);color:var(--fg)}
.mg-panel{background:var(--slot);border-radius:16px;padding:20px 20px 16px}
.mg-k{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;font-weight:600;color:var(--muted);margin:0 0 4px}
.mg-h{font-family:var(--display);font-weight:600;font-size:1.05rem;margin:0 0 12px;line-height:1.3}
.mg-row{display:grid;grid-template-columns:1fr 1fr;gap:16px}
@media (max-width:640px){.mg-row{grid-template-columns:1fr}}
.mg svg{display:block;width:100%;height:auto;overflow:visible}
.mg .ax{font-size:11px;fill:var(--muted);font-family:var(--ui)}
.mg .val{font-size:11px;fill:var(--fg);font-family:var(--ui);font-weight:600}
.mg .grid{stroke:var(--rule);stroke-width:1}
.mg .bar{fill:var(--accent)}
.mg .bar.part{fill:none;stroke:var(--accent);stroke-width:1.5;stroke-dasharray:3 2}
.mg .ln{fill:none;stroke:var(--fg);stroke-width:2}
.mg .dot{fill:var(--fg);stroke:var(--slot);stroke-width:2}
.mg .dot.part{fill:var(--slot);stroke:var(--fg)}
.mg .hit{fill:transparent}
.mg .hit:hover+.mk,.mg g:hover .mk{opacity:.75}
.mg-note{font-size:.8rem;color:var(--muted);margin:10px 0 0}
.mg-tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:12px}
@media (max-width:640px){.mg-tiles{grid-template-columns:1fr 1fr}}
.mg-tile{background:var(--card);border-radius:12px;padding:14px}
.mg-n{font-family:var(--display);font-weight:700;font-size:2rem;line-height:1;font-variant-numeric:tabular-nums}
.mg-l{font-weight:600;font-size:.9rem;margin-top:6px}
.mg-s{font-size:.8rem;color:var(--muted);margin-top:2px}
</style>"""

W, H, L, R, T, B = 320, 170, 30, 8, 18, 22


def month_label(m):
    return datetime.strptime(m, "%Y-%m").strftime("%b")


def panel(kicker, title, body):
    return f'<div class="mg-panel"><p class="mg-k">{kicker}</p><p class="mg-h">{title}</p>{body}</div>'


def bars(rows, partial):
    top = max(r["questionsAnswered"] for r in rows)
    top = ((top // 50) + 1) * 50
    pw, ph = W - L - R, H - T - B
    slot = pw / len(rows)
    bw = min(28, slot * 0.55)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Questions answered each month">']
    for v in (0, top // 2, top):
        y = T + ph - ph * v / top
        out.append(f'<line class="grid" x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text class="ax" x="{L-6}" y="{y+4:.1f}" text-anchor="end">{v}</text>')
    for i, r in enumerate(rows):
        v = r["questionsAnswered"]
        h = ph * v / top
        x = L + slot * i + (slot - bw) / 2
        y = T + ph - h
        part = r["month"] == partial
        cls = "bar part" if part else "bar"
        # 4px rounded data end, square at the baseline
        rad = min(4, h / 2)
        d = (f"M{x:.1f},{T+ph:.1f} V{y+rad:.1f} Q{x:.1f},{y:.1f} {x+rad:.1f},{y:.1f} "
             f"H{x+bw-rad:.1f} Q{x+bw:.1f},{y:.1f} {x+bw:.1f},{y+rad:.1f} V{T+ph:.1f} Z")
        tip = f"{month_label(r['month'])}{' so far' if part else ''}: {v} questions answered"
        out.append(f'<g><title>{html.escape(tip)}</title><rect class="hit" x="{L+slot*i:.1f}" y="{T}" width="{slot:.1f}" height="{ph}"/>'
                   f'<path class="mk {cls}" d="{d}"/>'
                   f'<text class="val" x="{x+bw/2:.1f}" y="{y-5:.1f}" text-anchor="middle">{v}</text></g>')
        out.append(f'<text class="ax" x="{x+bw/2:.1f}" y="{H-6}" text-anchor="middle">{month_label(r["month"])}</text>')
    out.append("</svg>")
    return "".join(out)


def score(rows, partial):
    pw, ph = W - L - R, H - T - B
    slot = pw / len(rows)
    out = [f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="Agent score each month, out of 100">']
    for v in (0, 50, 100):
        y = T + ph - ph * v / 100
        out.append(f'<line class="grid" x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text class="ax" x="{L-6}" y="{y+4:.1f}" text-anchor="end">{v}</text>')
    pts = []
    for i, r in enumerate(rows):
        s = r["agentScore"]["meanPercent"]
        x = L + slot * i + slot / 2
        pts.append((x, None if s is None else T + ph - ph * s / 100, r, s))
    full = [(x, y) for x, y, r, s in pts if y is not None and r["month"] != partial]
    if len(full) > 1:
        out.append('<polyline class="ln" points="' + " ".join(f"{x:.1f},{y:.1f}" for x, y in full) + '"/>')
    for x, y, r, s in pts:
        out.append(f'<text class="ax" x="{x:.1f}" y="{H-6}" text-anchor="middle">{month_label(r["month"])}</text>')
        if y is None:
            continue
        part = r["month"] == partial
        n = r["agentScore"]["scored"]
        tip = f"{month_label(r['month'])}{' so far' if part else ''}: {s:g} from {n} graded conversations"
        out.append(f'<g><title>{html.escape(tip)}</title><rect class="hit" x="{x-slot/2:.1f}" y="{T}" width="{slot:.1f}" height="{ph}"/>'
                   f'<circle class="mk dot{" part" if part else ""}" cx="{x:.1f}" cy="{y:.1f}" r="5"/>'
                   f'<text class="val" x="{x:.1f}" y="{y-10:.1f}" text-anchor="middle">{round(s)}</text></g>')
    out.append("</svg>")
    return "".join(out)


if __name__ == "__main__":
    out_dir, stats = sys.argv[1:3]
    fig = json.load(open(stats))["figures"]
    gen = datetime.fromisoformat(fig["generatedAt"].replace("Z", "+00:00"))
    asof = gen.strftime("%b %-d, %Y")
    rows = [r for r in fig["monthlyTrend"] if r["questionsAnswered"]]
    partial = gen.strftime("%Y-%m")
    note = (f'<p class="mg-note">{month_label(partial)} is a partial month, drawn open. '
            f'Hover a month for its count. As of {asof}.</p>') if rows and rows[-1]["month"] == partial else \
        f'<p class="mg-note">As of {asof}.</p>'
    trend = (CSS + '<div class="mg"><div class="mg-row">'
             + panel("Volume", "Questions answered, by month", bars(rows, partial))
             + panel("Quality", "Agent score, by month, out of 100", score(rows, partial))
             + "</div>" + note + "</div>")
    with open(os.path.join(out_dir, "over-time.html"), "w", encoding="utf-8") as f:
        f.write(trend)
    tiles = "".join(f'<div class="mg-tile"><div class="mg-n">{n}</div><div class="mg-l">{html.escape(l)}</div>'
                    f'<div class="mg-s">{html.escape(s)}</div></div>' for n, l, s in LOOP["tiles"])
    loop = (CSS + '<div class="mg">' + panel("Since late October", "The loop so far", f'<div class="mg-tiles">{tiles}</div>')
            + f'<p class="mg-note">Counted from our tickets and pull requests as of {LOOP["asof"]}. Not yet a live source.</p></div>')
    with open(os.path.join(out_dir, "the-loop-so-far.html"), "w", encoding="utf-8") as f:
        f.write(loop)
    print("wrote over-time, the-loop-so-far")
