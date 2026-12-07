"""Builds dashboard.html: one self-contained page, no server, no network needed."""
import datetime as dt
from html import escape
from pathlib import Path

import context
import inbox

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#ffffff,#120d0b);--ink:light-dark(#141414,#f4efec);--mute:light-dark(#5b5b5b,#b3aaa5);
--acc:#ff4a1c;--card:light-dark(#f5f3f1,#1e1714);--rule:light-dark(#e6e1dd,#2f2622)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 "Instrument Sans","Segoe UI",Roboto,Helvetica,Arial,sans-serif;overflow-x:clip}
.wrap{max-width:1240px;margin:0 auto;padding:clamp(24px,4vw,56px) max(5vw,16px)}
header{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:16px;align-items:end;border-bottom:3px solid var(--ink);padding-bottom:18px}
h1{font:800 clamp(34px,5vw,56px)/1 "Sofia Sans Condensed","Arial Narrow",sans-serif;letter-spacing:-.02em;margin:0}
.meta{color:var(--mute);font-size:14px;text-align:right}
.stats{display:flex;gap:28px;flex-wrap:wrap;margin-top:6px}
.stat b{display:block;font:800 40px/1 "Sofia Sans Condensed","Arial Narrow",sans-serif}
.stat span{font-size:13px;color:var(--mute)}
.stat.hot b{color:var(--acc)}
h2{font:800 26px/1.1 "Sofia Sans Condensed","Arial Narrow",sans-serif;margin:40px 0 14px}
#waiting{background:var(--acc);color:#fff;margin:28px calc(-1*max(5vw,16px)) 0;padding:24px max(5vw,16px)}
#waiting h2{margin-top:0;color:#fff}
#waiting ol{margin:0;padding:0;list-style:none;display:grid;gap:10px}
#waiting li{display:grid;grid-template-columns:7.5em 11em minmax(0,1fr);gap:12px;align-items:baseline;background:rgba(0,0,0,.14);border-radius:10px;padding:12px 14px}
#waiting .task{font-weight:700;font-size:18px}
#waiting .empty{font-size:18px}
.d{font-variant-numeric:tabular-nums;white-space:nowrap;font-size:14px;opacity:.85}
.p{font-weight:600;font-size:14px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:16px}
.card{background:var(--card);border-radius:14px;padding:18px;border-top:6px solid var(--ink)}
.card.paused,.card.parked{border-top-color:var(--mute)}
.card h3{margin:0 0 2px;font-size:20px}
.status{font-size:13px;color:var(--mute);margin-bottom:10px}
.card h4{margin:12px 0 4px;font-size:13px;color:var(--mute);font-weight:600}
.card ul{margin:0;padding-left:18px}.card li{margin:3px 0;font-size:15px}
.log{list-style:none;padding:0!important}.log li{display:grid;grid-template-columns:6.2em minmax(0,1fr);gap:8px}
table{width:100%;border-collapse:collapse;font-size:15px}
td{padding:9px 8px;border-bottom:1px solid var(--rule);vertical-align:top}
td.d{color:var(--mute)}
.scroll{overflow-x:auto}
footer{margin-top:40px;color:var(--mute);font-size:13px}
@media(max-width:700px){header{grid-template-columns:1fr}.meta{text-align:left}#waiting li{grid-template-columns:1fr;gap:2px}
table,tbody,tr,td{display:block}tr{border-bottom:1px solid var(--rule);padding:8px 0}td{border:0;padding:2px 0}}
"""


def waiting(items: "list[inbox.InboxItem]") -> "list[inbox.InboxItem]":
    return sorted((i for i in items if i.waiting), key=lambda i: i.date)


def _e(s) -> str:
    return escape(str(s), quote=True)


def _card(pc: context.ProjectContext) -> str:
    nxt = "".join(f"<li>{_e(s)}</li>" for s in pc.next_steps[:4]) or "<li>Nothing listed</li>"
    log = "".join(f'<li><span class="d">{_e(d)}</span><span>{_e(t)}</span></li>' for d, t in pc.latest[:3])
    cls = _e(pc.status.split()[0].lower()) if pc.status else ""
    return (f'<article class="card {cls}"><h3>{_e(pc.name)}</h3><div class="status">{_e(pc.status)}</div>'
            f"<h4>Next steps</h4><ul>{nxt}</ul><h4>Latest</h4><ul class=\"log\">{log}</ul></article>")


def render(projects, waiting_items, recent, generated: str, names: "dict | None" = None) -> str:
    names = names or {pc.slug: pc.name for pc in projects}
    label = lambda slug: names.get(slug, slug)  # noqa: E731
    if waiting_items:
        rows = "".join(f'<li><span class="d">{_e(i.date)}</span><span class="p">{_e(label(i.project))}</span>'
                       f'<span class="task">{_e(i.next)}</span></li>' for i in waiting_items)
        wait_html = f"<ol>{rows}</ol>"
    else:
        wait_html = '<p class="empty">Nothing is waiting on you.</p>'
    recent_rows = "".join(f'<tr><td class="d">{_e(i.date)}</td><td class="p">{_e(label(i.project))}</td>'
                          f"<td>{_e(i.what)}</td></tr>" for i in recent)
    active = sum(1 for p in projects if p.status.lower().startswith("active"))
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Venture OS dashboard</title>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;600;700&family=Sofia+Sans+Condensed:wght@800&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body><div class="wrap">
<header><div><h1>Venture OS</h1><div class="stats">
<div class="stat hot"><b>{len(waiting_items)}</b><span>waiting on you</span></div>
<div class="stat"><b>{active}</b><span>active projects</span></div>
<div class="stat"><b>{len(recent)}</b><span>recent handoffs</span></div></div></div>
<div class="meta">Updated {_e(generated)}<br>Rebuild with /venture-os:refresh</div></header>
<section id="waiting"><h2>Waiting on you</h2>{wait_html}</section>
<section><h2>Projects</h2><div class="grid">{"".join(_card(p) for p in projects)}</div></section>
<section><h2>Recent handoffs</h2><div class="scroll"><table><tbody>{recent_rows}</tbody></table></div></section>
<footer>Made with Venture OS · github.com/SayankSinghDhunna/venture-os</footer>
</div></body></html>
"""


def build(hq: Path, cfg: dict) -> Path:
    hq = Path(hq)
    items = inbox.read(hq / "inbox-archive.md") + inbox.read(hq / "inbox.md")
    projects = [context.parse_context(hq / "projects" / slug / "CONTEXT.md", slug) for slug in sorted(cfg["projects"])]
    names = {slug: p.get("name", slug) for slug, p in cfg["projects"].items()}
    recent = sorted(items, key=lambda i: i.date, reverse=True)[:15]
    generated = dt.datetime.now().strftime("%Y-%m-%d %H:%M")
    out = hq / "dashboard.html"
    out.write_text(render(projects, waiting(items), recent, generated, names))
    return out
