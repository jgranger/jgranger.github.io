#!/usr/bin/env python3
"""Render an article's index.mdx as a clean reading page for review.

    python3 writing-src/tools/preview.py writing-src/<slug>/index.mdx <out.html>
    python3 writing-src/tools/preview.py writing-src/<slug>/index.mdx <out.html> --publish=<page url>

Handles what the articles use: YAML frontmatter, ## headings, paragraphs,
*italic*, **bold**, [links](url), and {/* GRAPHIC: ... */} markers, which
render as labeled boxes where each graphic will go.
"""
import html
import os
import re
import sys
from datetime import datetime, timezone

import yaml

CSS = """
:root {
  /* Agentic Journey's palette and type (jgranger.github.io styles/globals.css): one style for
     everything under the writing page. Dark only, like the book. */
  --bg: #05070d; --elev: #0b1220; --fg: #e8eef5; --fg2: #c7d2de; --muted: #8a9bb0;
  --body-ink: oklch(0.872 0.01 258.338);
  --cyan: #22d3ee; --violet: #a78bfa; --magenta: #ec4899;
  --rule: color-mix(in oklab, var(--cyan) 25%, transparent);
  --accent: var(--cyan); --slot: var(--elev); --people: var(--violet); --card: var(--elev);
  --display: "Fraunces", ui-serif, Georgia, serif;
  --body: "Public Sans", ui-sans-serif, system-ui, sans-serif;
  --ui: "Public Sans", ui-sans-serif, system-ui, sans-serif;
  --reading: min(100%, 58rem); --wide: min(100%, 72rem);
  --text-h1: clamp(2.25rem, 1.7rem + 2.8vw, 4.5rem);
  --text-h2: clamp(1.75rem, 1.4rem + 1.6vw, 2.75rem);
  --text-h3: clamp(1.4rem, 1.2rem + 0.6vw, 1.75rem);
  --text-lead: clamp(1.25rem, 1.1rem + 0.6vw, 1.625rem);
  --text-p1: clamp(1.1875rem, 1.05rem + 0.55vw, 1.375rem);
  color-scheme: dark;
}
* { box-sizing: border-box; }
html { -webkit-text-size-adjust: 100%; overflow-x: clip; }
body { margin: 0; background: var(--bg); color: var(--fg); font-family: var(--body);
  -webkit-font-smoothing: antialiased; padding-bottom: 6rem; }
.fig .lt { display: none }
.mast { max-width: 84rem; margin: 0 auto; }
.mast > div { display: flex; align-items: center; justify-content: space-between; gap: 1rem; min-height: 4rem;
  margin-inline: clamp(1rem, 3.5vw, 3rem); border-bottom: 1px solid var(--rule); font-family: var(--display); }
.mast a { color: var(--fg); text-decoration: none; min-height: 2.75rem; display: inline-flex; align-items: center; }
.mast .who { font-size: clamp(1rem, 1.5vw, 1.25rem); }
.mast nav { display: flex; gap: clamp(1rem, 3vw, 2.5rem); font-size: 0.95rem; }
.mast nav a { color: var(--fg2); } .mast a:hover { color: var(--cyan); }
.bar { font-family: var(--ui); font-size: 0.8rem; color: var(--muted); max-width: var(--reading); margin: 0 auto;
  border-bottom: 1px solid var(--rule); padding-block: 0.75rem;
  display: flex; flex-wrap: wrap; gap: 0.25rem 1rem; justify-content: space-between; }
.bar b { color: var(--accent); font-weight: 600; letter-spacing: 0.06em; text-transform: uppercase; }
article { display: flex; flex-direction: column; align-items: center;
  padding: clamp(2.5rem, 6vw, 5rem) clamp(1rem, 3.5vw, 3rem) 0; }
article > * { width: var(--reading); }
.eyebrow { font-size: 0.8rem; letter-spacing: 0.0625rem; text-transform: uppercase; color: var(--muted); margin: 0 0 0.5rem; }
h1 { font-family: var(--display); font-weight: 600; font-size: var(--text-h1); line-height: 1.08;
  margin: 0; text-wrap: balance; }
.sub { font-size: var(--text-lead); line-height: 1.45; color: var(--fg2); margin: 1rem 0 0; text-wrap: pretty; }
.byline { font-size: 0.95rem; color: var(--muted); margin: 1.25rem 0 clamp(2.5rem, 5vw, 3.5rem); }
h2 { font-family: var(--display); font-weight: 600; font-size: var(--text-h2); line-height: 1.15;
  margin: clamp(3rem, 6vw, 4.5rem) 0 1.25rem; text-wrap: balance; color: #fff; }
h3 { font-family: var(--display); font-weight: 600; font-size: var(--text-h3); line-height: 1.5;
  margin: 2.25rem 0 0.9rem; color: #fff; }
p { font-size: var(--text-p1); line-height: 1.72; margin: 0 0 1.25em; color: var(--body-ink); text-wrap: pretty; }
a { color: var(--cyan); }
.fig { width: var(--wide); margin: 2rem 0 3rem; font-family: var(--ui); }
.fig.island { min-height: 12rem; }
.fig.island.film { width: min(100%, 80rem); }
.fig img, .fig video { display: block; width: 100%; height: auto; }
.fig figcaption { font-size: 0.9rem; color: var(--muted); margin-top: 0.75rem; line-height: 1.5; }
.fig noscript p { font-size: 1rem; color: var(--muted); }
.slot { font-family: var(--ui); background: var(--slot); border: 1px dashed var(--accent);
  border-radius: 6px; padding: 1rem 1.1rem; margin-block: 0.75rem; display: flex; flex-direction: column; gap: 0.35rem; }
.slot .k { font-size: 0.72rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); font-weight: 600; }
.slot .n { font-weight: 600; font-size: 0.98rem; }
.slot .d { font-size: 0.88rem; color: var(--muted); line-height: 1.5; }
@media (max-width: 639px) { p { line-height: 1.75; } }
"""

FONTS = ('<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,400..700'
         '&family=Public+Sans:ital,wght@0,400..700;1,400&display=swap">')

# Graphics drawn by momoProto's own components (tools/islands), by the marker's slug.
ISLANDS = {"slack-film", "the-learning-flywheel", "the-answer-path", "how-the-team-answers-back",
           "how-a-corrected-answer-is-scored", "outcomes-bar", "how-it-performs", "where-the-answer-lived"}
ISLAND_FALLBACK = "This graphic is drawn by a script. Turn on JavaScript to see it."


def inline(text: str) -> str:
    t = html.escape(text, quote=False)
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2">\1</a>', t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![*\w])\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    return t


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def slot(body: str, graphics_dir: str) -> str:
    kind, _, rest = body.partition(":")
    rest = rest.strip()
    m = re.match(r'"?([^"(.]+?)"?\s*\(([^)]*)\)\.?\s*(.*)', rest, re.S)
    name, desc = (m.group(1).strip(), m.group(3).strip()) if m else (rest, "")
    if slug(name) in ISLANDS:
        film = " film" if slug(name) == "slack-film" else ""
        return (f'<figure class="fig island{film}"><div data-island="{slug(name)}">'
                f'<noscript><p>{ISLAND_FALLBACK}</p></noscript></div></figure>')
    built = os.path.join(graphics_dir, slug(name) + ".html")
    if os.path.exists(built):
        with open(built, encoding="utf-8") as f:
            return f'<figure class="fig">{f.read()}</figure>'
    live = "LIVE" in desc
    desc = desc.replace("LIVE from /api/ask-product-stats.", "").strip()
    label = f"{kind.strip().title()} · {'live numbers' if live else 'no live data'}"
    return (f'<div class="slot"><span class="k">{html.escape(label)}</span>'
            f'<span class="n">{html.escape(name)}</span>'
            + (f'<span class="d">{html.escape(desc)}</span>' if desc else "") + "</div>")


def render(src: str, graphics_dir: str) -> str:
    fm, body = {}, src
    if src.startswith("---\n"):
        _, raw, body = src.split("---\n", 2)
        fm = yaml.safe_load(raw) or {}
    out = []
    for block in re.split(r"\n\s*\n", body.strip()):
        b = block.strip()
        c = re.fullmatch(r"\{/\*\s*(.*?)\s*\*/\}", b, re.S)
        if c:
            out.append(slot(c.group(1), graphics_dir))
        elif b.startswith("### "):
            out.append(f"<h3>{inline(b[4:])}</h3>")
        elif b.startswith("## "):
            out.append(f"<h2>{inline(b[3:])}</h2>")
        elif b:
            out.append(f"<p>{inline(' '.join(b.splitlines()))}</p>")
    title = fm.get("title", "Draft")
    stamp = datetime.now(timezone.utc).astimezone().strftime("%b %-d, %Y, %-I:%M %p")
    head = (f"<title>{html.escape(title)}</title>\n"
            '<meta name="claude:viewport-fit-sides" content="cover">\n' + FONTS + f"\n<style>{CSS}</style>\n")
    bar = (f'<div class="bar"><span><b>Draft</b> · {html.escape(str(fm.get("audience", "")))} audience</span>'
           f"<span>Updated {stamp}</span></div>")
    top = ((f'<p class="eyebrow">{html.escape(fm["publisher"])} · Article</p>' if fm.get("publisher") else "")
           + f"<h1>{inline(title)}</h1>"
           + (f'<p class="sub">{inline(fm["subtitle"])}</p>' if fm.get("subtitle") else "")
           + f'<p class="byline">{html.escape(fm.get("author", ""))}</p>')
    islands = ('<script type="module" src="islands/islands.js"></script>\n'
               '<link rel="stylesheet" href="islands/style.css">\n') if 'data-island=' in "".join(out) else ""
    return head + islands + bar + "<article>" + top + "\n".join(out) + "</article>\n"


def publish(src: str, graphics_dir: str, url: str) -> str:
    """The same page as a standalone document for the public site: no draft bar,
    a link back to the writing list, the publish date, and link-card tags."""
    fm = yaml.safe_load(src.split("---\n", 2)[1]) or {}
    page = render(src, graphics_dir)
    page = page.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    page = re.sub(r'<div class="bar">.*?</div>', "", page, count=1, flags=re.S)
    date = fm.get("published")
    when = datetime.strptime(str(date), "%Y-%m-%d").strftime("%B %-d, %Y") if date else ""
    page = page.replace('</p><h2>', '</p><h2>', 1)
    page = re.sub(r'(<p class="byline">[^<]*)</p>',
                  lambda m: m.group(1) + (f' · <time datetime="{date}">{when}</time>' if when else "") + "</p>",
                  page, count=1)
    title, sub = html.escape(fm.get("title", "")), html.escape(fm.get("subtitle", ""))
    share_description = "What if every question an AI agent answered made it better at answering the next one? Ask Product demonstrates how we engineered a learning system that transforms everyday business interactions into measurable and lasting improvements in its capabilities." if url.rstrip('/').endswith('/writing/asking-around') else sub
    meta = (f'<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'<meta name="description" content="{sub}">\n<link rel="canonical" href="{url}">\n'
            f'<meta property="og:type" content="article">\n<meta property="og:title" content="{title}">\n'
            f'<meta property="og:description" content="{share_description}">\n<meta property="og:url" content="{url}">\n'
            f'<meta name="author" content="{html.escape(fm.get("author", ""))}">\n')
    if url.rstrip('/').endswith('/writing/asking-around'):
        meta += ('<meta property="og:image" content="https://jgranger.github.io/writing/asking-around/ask-product-flywheel-wide.png">\n'
                 '<meta property="og:image:type" content="image/png">\n'
                 '<meta property="og:image:width" content="2400">\n'
                 '<meta property="og:image:height" content="1254">\n'
                 '<meta property="og:image:alt" content="Ask Product learning flywheel showing how reviewed answers lead to code changes and requests for team knowledge.">\n')
    head, _, body = page.partition("<article>")
    mast = ('<header class="mast"><div><a class="who" href="../">Jonathan Granger</a>'
            + ('' if url.rstrip('/').endswith('/writing/asking-around') else
               '<nav><a href="../">Writing</a><a href="https://agentic-journey-content.onrender.com">Agentic Journey</a></nav>') +
            '</div></header>')
    tracking = "<script>\n(() => {\n  if (navigator.globalPrivacyControl || navigator.doNotTrack === \"1\") return;\n  let visitor;\n  try {\n    visitor = localStorage.getItem(\"aj_article_visitor\");\n    if (!/^[0-9a-f]{32}$/.test(visitor || \"\")) {\n      visitor = Array.from(crypto.getRandomValues(new Uint8Array(16)), n => n.toString(16).padStart(2, \"0\")).join(\"\");\n      localStorage.setItem(\"aj_article_visitor\", visitor);\n    }\n  } catch { return; }\n  let source = \"direct\";\n  try {\n    if (document.referrer) source = new URL(document.referrer).hostname.toLowerCase().replace(/[^a-z0-9.-]/g, \"\").slice(0, 100) || \"direct\";\n  } catch {}\n  const body = JSON.stringify({ visitor, source, path: location.pathname });\n  const send = () => fetch(\"https://agentic-journey-content.onrender.com/__article_visit\", {\n    method: \"POST\", body, keepalive: true, credentials: \"omit\",\n    headers: { \"Content-Type\": \"text/plain\" }\n  }).catch(() => {});\n  if (document.visibilityState === \"prerender\") document.addEventListener(\"visibilitychange\", send, { once: true });\n  else send();\n})();\n</script>" if url.rstrip("/").endswith("/writing/asking-around") else ""
    return ("<!doctype html>\n<html lang=\"en\">\n<head>\n" + meta + head + "</head>\n<body>\n"
            + mast + "<article>" + body + tracking + "</body>\n</html>\n")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    src_path, out_path = args[0], args[1]
    with open(src_path, encoding="utf-8") as f:
        src = f.read()
    graphics = os.path.join(os.path.dirname(src_path), "graphics")
    flag = next((a for a in sys.argv[1:] if a.startswith("--publish=")), None)
    page = publish(src, graphics, flag.split("=", 1)[1]) if flag else render(src, graphics)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(page)
