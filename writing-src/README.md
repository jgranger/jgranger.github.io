# Writing sources

The source for the articles under jgranger.github.io/writing/. Each article is a folder here
(`<slug>/index.mdx` and its `graphics/`), and `build.sh <slug>` writes the page GitHub Pages
serves to `writing/<slug>/`. Edit here, build, and commit both.

- `tools/preview.py` renders the page in Agentic Journey's style: the book's palette, Fraunces
  and Public Sans, the masthead and the chapter type scale.
- `tools/islands/` builds momoProto's Ask Product components (the Slack film, the learning
  flywheel and the rest) into `writing/<slug>/islands/`. Each one runs in its own shadow root in
  the book's palette, on a fixed figures snapshot. Nothing on the page calls momoGood.
- `tools/trend_graphics.py` draws the monthly charts from `graphics/stats-snapshot.json`.

These files are not part of the Next.js book build (see `tsconfig.json`'s `exclude`).
