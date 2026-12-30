"""Build a show-me page from a small JSON spec, then check it.

Usage: python3 build.py page.json [out.html] [--open-all] [--no-render]
--open-all writes every step open and every view visible, for review screenshots.
--no-render skips render.py (the measured check in Chrome and the screenshots).
A spec with "panels" builds a one-screen sheet. A spec with "views" builds a walkthrough:
tabs, one guided tour of steps per tab. A spec with "flows" builds flow pages: screens and
decisions joined by labelled links, with zoom, review marks and a full-size view (see flow.py).
Writes out.html (default: next to the JSON) with the CSS inlined, runs check.py, then render.py,
which opens the page in headless Chrome, measures it and saves screenshots in shots/ beside the
spec. Exits 1 on any ERROR.

The spec is the only source. Extra styles go in its "css" key and a part the builder lacks goes in
an "html" exhibit, so both survive a rebuild. The page records a hash of itself; if someone edits
it by hand, the next build stops instead of throwing the edit away.
"""
import hashlib
import json
import re
import subprocess
import sys
from html import escape as e
from pathlib import Path

sys.dont_write_bytecode = True
import diagrams  # noqa: E402
import flow as flow_pages  # noqa: E402
from exhibits import PLAIN, code  # noqa: E402

HERE = Path(__file__).resolve().parent
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500'
         '&family=IBM+Plex+Sans:wght@400;500;600&display=swap" rel="stylesheet">')
DRAWN = {"diagram": diagrams.diagram, "sequence": diagrams.sequence, "schema": diagrams.schema, "schedule": diagrams.schedule}
BUILT_MARK = re.compile(r"<!-- built by show-me build\.py from (.+?); edit the spec, not this file\. sha256:([0-9a-f]{64}) -->\n")
warnings = []


def exhibit(item, claim, where, required=True):
    kinds = [k for k in (*DRAWN, *PLAIN) if k in item]
    if len(kinds) > 1 or (required and not kinds):
        sys.exit(f"{where}: needs {'exactly' if required else 'at most'} one of {', '.join((*DRAWN, *PLAIN))}, got {kinds}")
    if not kinds:
        return ""
    k = kinds[0]
    inner = DRAWN[k](item[k], claim, warnings) if k in DRAWN else PLAIN[k](item[k])
    cap = f'<p class="caption">{code(item["caption"])}</p>' if item.get("caption") else ""
    return inner + cap


def panel(i, p):
    ref = f'<span class="ref">{code(p["ref"])}</span>' if p.get("ref") else ""
    half = " w6" if p.get("half") else ""
    body = exhibit(p, p["title"], f"panel {chr(65 + i)}")
    return (f'<section class="panel{half}"><header><span class="badge">{chr(65 + i)}</span>'
            f'<div><h2>{code(p["title"])}</h2>{ref}</div></header><div class="body">{body}</div></section>')


def view(vi, v, open_all):
    steps = []
    for si, s in enumerate(v["steps"]):
        body = f'<p>{code(s["body"])}</p>' if s.get("body") else ""
        body += exhibit(s, s["title"], f"view '{v['label']}' step {si + 1}", required=False)
        open_ = " open" if si == 0 or open_all else ""
        steps.append(f'<details class="step"{open_} data-step="{si}"><summary><span class="num">{si + 1}</span>'
                     f'<h3>{code(s["title"])}</h3></summary><div class="body">{body}</div></details>')
    summary = f'<p class="vsum">{code(v["summary"])}</p>' if v.get("summary") else ""
    nav = (f'<div class="tour"><button type="button" data-go="-1">Previous step</button>'
           f'<span class="pos">Step 1 / {len(steps)}</span><button type="button" data-go="1">Next step</button></div>')
    return (f'<section class="view" id="view-{vi}" data-view="{vi}"><h2 class="vtitle">{code(v["label"])}</h2>'
            f'{summary}{nav}{"".join(steps)}</section>')


TOUR_JS = """<script>
(()=>{document.documentElement.classList.add('js');
const views=[...document.querySelectorAll('.view')],tabs=[...document.querySelectorAll('.tabs button')];
function show(i){views.forEach((v,j)=>v.hidden=j!==i);tabs.forEach((t,j)=>t.setAttribute('aria-selected',j===i));}
tabs.forEach((t,i)=>t.addEventListener('click',()=>show(i)));
views.forEach(v=>{const s=[...v.querySelectorAll('.step')],pos=v.querySelector('.pos');let cur=0;
function go(n){cur=Math.max(0,Math.min(s.length-1,n));s.forEach((d,j)=>d.open=j===cur);
pos.textContent='Step '+(cur+1)+' / '+s.length;s[cur].scrollIntoView({block:'nearest'});}
v.querySelectorAll('[data-go]').forEach(b=>b.addEventListener('click',()=>go(cur+Number(b.dataset.go))));
s.forEach((d,j)=>d.querySelector('summary').addEventListener('click',()=>{cur=j;pos.textContent='Step '+(j+1)+' / '+s.length;}));});
document.addEventListener('keydown',ev=>{if(ev.target.closest('input,textarea'))return;
const v=views.find(x=>!x.hidden);if(!v)return;if(ev.key==='ArrowRight'||ev.key==='n')v.querySelector('[data-go="1"]').click();
if(ev.key==='ArrowLeft'||ev.key==='p')v.querySelector('[data-go="-1"]').click();
const k=Number(ev.key);if(k>=1&&k<=views.length)show(k-1);});
if(views.length)show(0);})();
</script>"""


def mark(spec_name, page):
    """The line that records which spec made the page and the hash of everything else in it."""
    return (f"<!-- built by show-me build.py from {spec_name}; edit the spec, not this file. "
            f"sha256:{hashlib.sha256(page.encode()).hexdigest()} -->\n")


def page_html(spec, content, kind, script):
    lead = spec["lead"]
    points = "".join(f"<li>{code(p)}</li>" for p in lead.get("points", []))
    css = "\n".join((HERE.parent / "assets" / f).read_text() for f in ("base.css", "sheet.css"))
    extra = f"\n<style>\n{spec['css']}\n</style>" if spec.get("css") else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(spec["title"])}</title>
{FONTS}
<style>
{css}
</style>{extra}
</head>
<body>
<div class="sheet {kind}">
<div class="titleblock"><h1>{e(spec["title"])}</h1><span class="meta">{e(spec.get("meta", ""))}</span></div>
<div class="lead"><p>{code(lead["answer"])}</p><ul>{points}</ul></div>
{content}
</div>
{script}
</body>
</html>
"""


def refuse_hand_edit(out, spec_name):
    if not out.exists():
        return
    old = out.read_text()
    found = BUILT_MARK.search(old)
    if found and hashlib.sha256(BUILT_MARK.sub("", old, count=1).encode()).hexdigest() != found.group(2):
        sys.exit(f"{out} was edited by hand after it was built; building again would lose that edit.\n"
                 f"Move the change into {spec_name}: styles go in its \"css\" key, a missing part goes "
                 f"in an \"html\" exhibit. Then delete {out.name} and build again.")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    open_all = "--open-all" in sys.argv
    spec_path = Path(args[0])
    spec = json.loads(spec_path.read_text())
    spec_dir = spec_path.resolve().parent
    out = Path(args[1]) if len(args) > 1 else spec_path.with_suffix(".html")
    if "views" in spec:
        tabs = "".join(f'<button type="button" role="tab">{code(v["label"])}</button>' for v in spec["views"])
        content = (f'<nav class="tabs" role="tablist">{tabs}</nav>'
                   f'<div class="views">{"".join(view(i, v, open_all) for i, v in enumerate(spec["views"]))}</div>')
        kind, script = "walkthrough", ("" if open_all else TOUR_JS)
    elif "flows" in spec:
        flow_js = f"<script>{(HERE.parent / 'assets' / 'flow.js').read_text()}</script>"
        content, script = flow_pages.flow_page(spec, spec_dir, exhibit, [*DRAWN, *PLAIN], code, warnings, flow_js)
        kind = "flowpage"
    else:
        content = f'<div class="grid">{"".join(panel(i, p) for i, p in enumerate(spec["panels"]))}</div>'
        kind, script = "sheet", ""
    page = page_html(spec, content, kind, script)
    refuse_hand_edit(out, spec_path.name)
    page = page.replace("<!doctype html>\n", "<!doctype html>\n" + mark(spec_path.name, page), 1)
    out.write_text(page)
    print(f"wrote {out}")
    for w in warnings:
        print(f"WARN {w}")
    status = subprocess.run([sys.executable, str(HERE / "check.py"), str(out)]).returncode
    if "--no-render" not in sys.argv:
        status |= subprocess.run([sys.executable, str(HERE / "render.py"), str(out), str(spec_dir / "shots")]).returncode
    return status


if __name__ == "__main__":
    sys.exit(main())
