# Build and check

Every page is built the same way. You write only the content, as a small JSON file. `scripts/build.py` adds the premade layout, CSS, both themes and the drawing, then runs the checks. Do not write or read HTML or CSS for a page.

## Start

**Where it lives.** Every sheet gets its own folder, chosen once when the request starts, and reused for every fix of that sheet:

```
.show-me/<YYYY-MM-DD>-<topic-slug>/
  sheet.json     what you write
  sheet.html     what build.py makes
  shots/         sheet-desktop.png, sheet-phone.png, sheet-dark.png (the build makes them)
```

Put `.show-me/` in the working directory, or where the user names. In a git repo, add `.show-me/` to `.git/info/exclude` (local only, never edit the repo's `.gitignore`) unless the user wants sheets committed. A new request gets a new folder, so earlier sheets stay intact.

Read first. Get the real names, numbers, paths and examples. Never invent data; label a guess as a guess. A claim about code carries its `file:line`.

Copy the closest spec from `examples/README.md` before you write one from nothing.

## Build

1. `python3 <this skill>/scripts/build.py .show-me/<folder>/sheet.json` writes `sheet.html` beside it and checks it twice. `check.py` reads the source: contrast under 4.5:1 in either theme, CSS text under 14 px, no lead or more than 6 panels (sheets only) are errors; label-style titles, unlabelled arrows, long sentences, more than 450 words and words to replace are warnings. `render.py` then opens the page in headless Chrome at desktop and phone width and measures what the reader sees: text drawn under 12 px (a diagram scaled down), a screenshot cut off in the full-size view, or a part past the edge of a phone screen are errors. Fix the JSON and build again.
2. **Look at it.** The build saves `shots/sheet-desktop.png`, `sheet-phone.png`, `sheet-dark.png` and, for a flow page, `sheet-open.png` (one screen at full size). Read each one. Fix clipped text, overlaps, crossed lines and anything hard to read. At most two rounds of fixes. If the build prints `NOT RENDERED`, no browser could open the page: say so, and set `SHOW_ME_BROWSER` to a working Chrome or Chromium (a snap Chromium often cannot start headless). Never report that it looks right unseen.
3. **Need a part the builder does not have?** Put it in the spec, never in the HTML: a page-level `"css"` string for styles, and an `"html"` exhibit for a panel, step or flow state the builder cannot draw. Use the CSS variables (`--ink`, `--note`, `--ok`, `--bad`, `--muted`, `--paper`, `--fill`) so both themes work. Both are checked like the rest. The page records a hash of itself, so a hand edit stops the next build instead of being lost.

## Hand it over

- **For you** (`/show-me sheet`): give the full path of `sheet.html` and open it (`xdg-open` or `open`).
- **For others** (`/show-me share`): publish it as a private Artifact if the tool exists and give the link. Before you publish, remove anything private: hostnames, IPs, customer names, keys.
