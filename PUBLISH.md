# Publish manifest

What the page needs to run, so the publish step is a copy and not a judgement.

## Publish exactly this

- `index.html` — the whole game. One file, 43,641 bytes, no build step.

That is the complete list. The page loads nothing else: it has no `<script src>`, no
`<link rel="stylesheet">`, no font files, no images on disk and no network requests. The
favicon is an inline `data:` URI inside `index.html`, and every byte of CSS and JS is in
the same file. Serving `index.html` at the site root is a working deployment.

## Do not publish

- `tests/` — the harness. `frames.mjs`, `gate.py`, `pinned.py`, `smoke.cjs`, `bot.js`,
  `frozen.js`, `layouts.py`. Several contain absolute sandbox paths; none is needed by a
  visitor.
- `docs/` — `screenshot.jpg` and other working images.
- `CHECKPOINT.md`, `CURRENT_TASK.md`, `HANDOFF.md`, `README.md` — the lane record.
- `PUBLISH.md` — this file.

## How to verify a published tree

Serve or fetch the deployed root and confirm two things:

1. `index.html` is 43,641 bytes and its sha256 matches the committed file.
2. No other path resolves. In particular `/tests/smoke.cjs` and `/CHECKPOINT.md` return 404.

## Constraint on the file itself

`index.html` is authored on very few lines. A `//` comment inside a single-line body
swallows the rest of the line and breaks the page; the smoke test catches it, so run
`node tests/smoke.cjs` before publishing anything edited.
