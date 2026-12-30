"""Build the picture page from pr.json, hero.js and files.json. Refuses when a changed file is not covered.

Usage: python3 build.py <work folder> [--no-render]

--no-render writes the HTML only and starts no browser: no PDF, no previews, no layout check.
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
BROWSERS = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome", "msedge",
            "microsoft-edge"]
BROWSER_PATHS = ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
                 "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
for root in filter(None, map(os.environ.get, ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"))):
    BROWSER_PATHS += [root + r"\Google\Chrome\Application\chrome.exe", root + r"\Microsoft\Edge\Application\msedge.exe"]


def esc(value):
    return html.escape(str(value or ""), quote=True)


def check(page, collected, icons):
    problems = []
    plan = collected.get("plan")

    def need(where, item, *names):
        problems.extend("%s: '%s' is empty" % (where, n) for n in names if not str(item.get(n) or "").strip())

    need("pr.json", page, "work_item", "title", *([] if plan else ["commit"]))
    if page.get("commit") != collected["commit"]:
        problems.append("pr.json is for another commit than files.json")
    for name in ("ink", "sky", "accent"):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", page.get("palette", {}).get(name, "")):
            problems.append("palette.%s must be a colour such as #0c2f36" % name)
    states = [s.get("id", "") for s in page.get("states", [])]
    if states[:2] != ["before", "after"] or not all(re.fullmatch("[a-z]+", s) for s in states):
        problems.append("states must start with before and after; ids use small letters only")
    for state in page.get("states", []):
        need("state " + state.get("id", "?"), state, "button", "heading", "caption")

    changes = [c for chapter in page.get("chapters", []) for c in chapter["changes"]]
    if not changes:
        problems.append("there are no changes in chapters")
    for number, change in enumerate(changes, 1):
        where = "change %d" % number
        need(where, change, "title", "who", "icon", *([] if plan else ["files"]))
        if change.get("icon") not in icons:
            problems.append("%s: unknown icon '%s'" % (where, change.get("icon")))
        for side in ("before", "after"):
            need("%s %s" % (where, side), change.get(side, {}), "label", "text")
            if change.get(side, {}).get("flow") not in ("pass", "block") or \
                    not isinstance(change.get(side, {}).get("good"), bool):
                problems.append("%s %s: flow must be pass or block, good must be true or false" % (where, side))
    for number, question in enumerate(page.get("questions", []), 1):
        need("question %d" % number, question, "title", "text", "source")

    covered = {f for c in changes for f in c.get("files", [])} | set(page.get("other_files", {}))
    changed = {f["path"] for f in collected["files"]}
    problems += ["not covered: " + f for f in sorted(changed - covered)]
    problems += ["not in this pull request: " + f for f in sorted(covered - changed)]
    problems += ["other_files: say what changed in " + f for f, w in page.get("other_files", {}).items() if not w.strip()]
    return problems


def section(title, body, kind="white"):
    return '<section class="%s"><div class="wrap"><h2>%s</h2>%s</div></section>' % (kind, esc(title), body)


def picture(change, side):
    return '<div data-picture="%s"></div>' % esc(json.dumps(
        {"who": change["who"], "color": change.get("color"), "icon": change["icon"], **change[side]}))


def short_names(paths):
    """The file name, with as many folders in front as it takes to tell two files of the same name apart."""
    def tail(path, parts):
        return "/".join(path.split("/")[-parts:])

    names = {}
    for path in paths:
        parts = 1
        while tail(path, parts) != path and sum(tail(other, parts) == tail(path, parts) for other in paths) > 1:
            parts += 1
        names[path] = tail(path, parts)
    return names


def file_table(rows):
    half = (len(rows) + 1) // 2
    head = "<table><tr><th>File</th><th>Lines</th><th>What changed</th></tr>"
    return '<div class="files">%s</div>' % "".join(
        head + "".join(part) + "</table>" for part in (rows[:half], rows[half:]) if part)


def page_body(page, collected):
    number, cards_of, sections = 0, {}, []
    names = short_names([f["path"] for f in collected["files"]])
    for chapter in page["chapters"]:
        cards = ""
        for change in chapter["changes"]:
            number += 1
            for path in change.get("files", []):
                cards_of.setdefault(path, []).append(number)
            api = "<code>%s</code>" % esc(change["api"]) if change.get("api") else ""
            cards += ('<article class="card" id="c%d"><h3><b class="n">%d</b>%s</h3><div class="pair">%s%s</div>'
                      '<div class="pair"><p><strong>Before.</strong> %s</p><p><strong>After.</strong> %s</p></div>%s'
                      '<div class="names">%s</div></article>') % (
                number, number, esc(change["title"]), picture(change, "before"), picture(change, "after"),
                esc(change["before"]["text"]), esc(change["after"]["text"]), api,
                esc(", ".join(sorted({names[p] for p in change.get("files", [])}))))
        count = len(chapter["changes"])
        sections.append(section("%s: %d change%s" % (chapter["title"], count, "s" * (count > 1)),
                                '<div class="cards">%s</div>' % cards))

    notice = "".join('<div><i data-person="%s"></i><div><strong>%s</strong><p>%s</p></div></div>' % (
        esc(n.get("color")), esc(n["who"]), esc(n["text"])) for n in page.get("notice", []))
    if page.get("unchanged"):
        notice += "<div><p><strong>Unchanged.</strong> %s</p></div>" % esc(page["unchanged"])
    if notice:
        sections.append(section("What people will notice", '<div class="notice">%s</div>' % notice))

    asks = "".join('<div class="ask" id="q%d"><b>?</b><div><h3>%s</h3><p>%s</p><small>%s</small></div></div>' % (
        i, esc(q["title"]), esc(q["text"]), esc(q["source"])) for i, q in enumerate(page.get("questions", []), 1))
    if page.get("loose_ends"):
        asks += '<div class="ask loose"><b>–</b><div><h3>Loose ends</h3><p>%s</p></div></div>' % esc(page["loose_ends"])
    if asks:
        asked = "Questions to settle first" if collected.get("plan") else "Questions for the author"
        sections.append(section(asked if page.get("questions") else "Loose ends", asks, "dark"))

    code, tests = [], []
    for f in collected["files"]:
        links = ", ".join('<a href="#c%d">%d</a>' % (n, n) for n in cards_of.get(f["path"], []))
        what = "; ".join(filter(None, ["Change " + links if links else "", esc(page["other_files"].get(f["path"]))]))
        row = '<tr><td title="%s">%s</td><td>+%s −%s</td><td>%s</td></tr>' % (
            esc(f["path"]), esc(names[f["path"]]), f["added"], f["deleted"], what)
        (tests if re.search(r"(^|/)(test|tests|__tests__)/|\.(spec|test)\.", f["path"]) else code).append(row)
    for name, rows in (("changed file", code), ("test file", tests)):
        if rows:
            sections.append(section("%d %s%s" % (len(rows), name, "s" * (len(rows) > 1)), file_table(rows)))
    return "".join(sections), number


def render(page, collected, hero):
    body, count = page_body(page, collected)
    states = page["states"]
    lines = [sum(int(f[k]) for f in collected["files"] if f[k].isdigit()) for k in ("added", "deleted")]
    where = " · ".join(filter(None, ["PR %s" % page["pr"] if page.get("pr") and page["work_item"] != "Pull request %s" % page["pr"] else "", page.get("target")]))
    ref = esc(" · ".join(filter(None, [page["work_item"], page["title"], where])))
    facts = "%d files, +%s −%s, %d changes. Made from commit %s." % (
        len(collected["files"]), *("{:,}".format(n) for n in lines), count, esc(page["commit"][:11]))
    if collected.get("plan"):
        facts = "%d change%s. Shows what is planned, not what was built." % (count, "s" * (count > 1))
    data = {"states": states, "ink": page["palette"]["ink"], "sky": page["palette"]["sky"]}
    values = {
        "TITLE": esc("%s: %s" % (page["work_item"], page["title"])),
        "REF": ref,
        "FACTS": facts,
        "VARS": ";".join("--%s:%s" % (k, page["palette"][k]) for k in ("ink", "sky", "accent")),
        "STATE_CSS": "".join('.s-%s [class*="on-"]:not(.on-%s){display:none}' % (s["id"], s["id"]) for s in states),
        "BUTTONS": "".join('<button data-state="%s">%s</button>' % (s["id"], esc(s["button"])) for s in states),
        "PRINT": "".join('<div class="print"><div class="wrap"><div class="ref">%s · %s</div><h2>%s</h2><div data-scene="%s"></div>'
                         '<p class="caption">%s</p><p class="facts">%s</p></div></div>' % (
                             ref, esc(s["button"]), esc(s["heading"]), s["id"], esc(s["caption"]), facts)
                         for s in states),
        "BODY": body, "DATA": json.dumps(data).replace("</", "<\\/"),
        "LIBRARY": (ASSETS / "library.js").read_text(encoding="utf-8"), "HERO": hero}
    template = (ASSETS / "template.html").read_text(encoding="utf-8")
    return re.sub(r"\{\{([A-Z_]+)\}\}", lambda m: values[m.group(1)], template)


def browser_run(browser, *args):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) if sys.version_info >= (3, 10) \
            else tempfile.TemporaryDirectory() as profile:
        return subprocess.run(
            [browser, "--headless=new", "--disable-gpu", "--no-first-run", "--hide-scrollbars",
             "--user-data-dir=" + profile, "--virtual-time-budget=4000", *args],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=120).stdout.decode("utf-8", "replace")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    folders = [a for a in sys.argv[1:] if a != "--no-render"]
    if len(folders) != 1:
        sys.exit("Usage: build.py <work folder> [--no-render]")
    work = Path(folders[0]).expanduser().resolve()
    read = lambda name: (work / name).read_text(encoding="utf-8")
    page, collected, hero = json.loads(read("pr.json")), json.loads(read("files.json")), read("hero.js")
    page.setdefault("other_files", {})
    library = (ASSETS / "library.js").read_text(encoding="utf-8")
    icons = set(re.findall(r"^  (\w+): '", library, re.M))
    problems = check(page, collected, icons)
    if problems:
        sys.exit("Not built. %d problems:\n- %s" % (len(problems), "\n- ".join(problems)))

    name = "PR-%s" % page["pr"] if page.get("pr") else work.name
    target = work / (name + ".html")
    target.write_text(render(page, collected, hero), encoding="utf-8")
    print("Plan: compare the cards with plan.md yourself, the build cannot." if collected.get("plan")
          else "All %d files covered." % len(collected["files"]))
    print("HTML: %s" % target)

    if "--no-render" in sys.argv:
        print("No PDF, previews or layout check. In your own browser, open the page with %s, and read "
              "[innerWidth, document.documentElement.dataset.problems]. [] means that everything fits. If the width is "
              "under 900, make the window wider and reload: the check runs once, when the page loads."
              % ", ".join("?still=" + s["id"] for s in page["states"]))
        return
    browser = os.environ.get("PR_PICTURE_BROWSER") or next(filter(None, map(shutil.which, BROWSERS)), None) \
        or next((p for p in BROWSER_PATHS if Path(p).exists()), None)
    if not browser:
        sys.exit("No PDF and no layout check: Chrome, Chromium or Edge was not found. "
                 "Set PR_PICTURE_BROWSER to its path, or print the HTML to PDF from any browser.")
    url = target.as_uri()
    found = re.search(r'data-problems="([^"]*)"', browser_run(browser, "--window-size=1400,1000", "--dump-dom", url))
    layout = json.loads(html.unescape(found.group(1))) if found else ["the page did not run; check hero.js"]
    for state in page["states"]:
        browser_run(browser, "--window-size=1400,1250", "--screenshot=%s" % (work / ("preview-%s.png" % state["id"])),
                    url + "?still=" + state["id"])
    pdf = work / (name + ".pdf")
    pdf.unlink(missing_ok=True)
    browser_run(browser, "--no-pdf-header-footer", "--print-to-pdf=%s" % pdf, url + "?still=after")
    print("PDF: %s" % pdf if pdf.exists() else "The browser made no PDF.")
    if layout or not pdf.exists():
        sys.exit("Layout problems:\n- " + "\n- ".join(layout or ["no PDF"]))
    print("Layout check passed. Now look at the previews and the PDF.")


if __name__ == "__main__":
    main()
