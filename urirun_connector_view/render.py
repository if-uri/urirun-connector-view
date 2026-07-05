# Author: Tom Sapletta · Part of the ifURI solution.
"""Render the autonomous-work state into ONE self-contained, theme-aware HTML page.

No external resources (CSP-safe): inline CSS, system fonts, no fetch. The dashboard serves the
returned string at a single URL. Pure function of the state dict — easy to test.
"""
from __future__ import annotations

import html as _html
from typing import Any

_CSS = """
:root{--ground:#0e1417;--surface:#151d21;--line:#26343a;--ink:#e7eef1;--dim:#8ea3ab;--faint:#5a6b73;
--accent:#4bb3a6;--run:#5aa0e0;--done:#57b98a;--block:#d99a4e;--plan:#a493d6;
--run-bg:rgba(90,160,224,.14);--done-bg:rgba(87,185,138,.14);--block-bg:rgba(217,154,78,.15);--plan-bg:rgba(164,147,214,.14);
--mono:ui-monospace,"SF Mono","Cascadia Code",Menlo,Consolas,monospace;--sans:-apple-system,"Segoe UI",system-ui,sans-serif}
@media (prefers-color-scheme:light){:root{--ground:#f5f4ef;--surface:#fff;--line:#e3e1d8;--ink:#18211f;--dim:#54646b;--faint:#8b9aa0;
--accent:#2f8f84;--run:#3a7fc0;--done:#3f9d6f;--block:#c07d2a;--plan:#7a67bf;
--run-bg:rgba(58,127,192,.1);--done-bg:rgba(63,157,111,.1);--block-bg:rgba(192,125,42,.12);--plan-bg:rgba(122,103,191,.1)}}
:root[data-theme="light"]{--ground:#f5f4ef;--surface:#fff;--line:#e3e1d8;--ink:#18211f;--dim:#54646b;--faint:#8b9aa0;
--accent:#2f8f84;--run:#3a7fc0;--done:#3f9d6f;--block:#c07d2a;--plan:#7a67bf;
--run-bg:rgba(58,127,192,.1);--done-bg:rgba(63,157,111,.1);--block-bg:rgba(192,125,42,.12);--plan-bg:rgba(122,103,191,.1)}
*{box-sizing:border-box}body{margin:0;background:var(--ground);color:var(--ink);font:14px/1.5 var(--sans)}
.wrap{max-width:1120px;margin:0 auto;padding:36px 22px 60px}
.eyebrow{font-family:var(--mono);font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin:0 0 8px}
h1{font-size:24px;margin:0 0 6px;letter-spacing:-.01em;font-weight:650}
.lede{color:var(--dim);max-width:64ch;margin:0}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:24px 0}
.tile{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:15px 17px}
.tile .n{font-size:29px;font-weight:640;font-variant-numeric:tabular-nums;line-height:1}
.tile .k{font-family:var(--mono);font-size:10.5px;letter-spacing:.12em;text-transform:uppercase;color:var(--dim);margin-top:7px}
.tile.run .n{color:var(--run)}.tile.plan .n{color:var(--plan)}.tile.done .n{color:var(--done)}.tile.block .n{color:var(--block)}
.tile .bar{height:3px;border-radius:2px;margin-top:11px;opacity:.7}
.tile.run .bar{background:var(--run)}.tile.plan .bar{background:var(--plan)}.tile.done .bar{background:var(--done)}.tile.block .bar{background:var(--block)}
.lanes{display:grid;grid-template-columns:1fr 1fr;gap:15px}
.lane{background:var(--surface);border:1px solid var(--line);border-radius:10px;overflow:hidden}
.lane>h2{display:flex;align-items:center;gap:9px;margin:0;padding:14px 17px 12px;font-size:12px;letter-spacing:.1em;
text-transform:uppercase;color:var(--dim);border-bottom:1px solid var(--line);font-weight:600}
.lane>h2 .dot{width:8px;height:8px;border-radius:50%}
.lane.run h2 .dot{background:var(--run)}.lane.plan h2 .dot{background:var(--plan)}.lane.done h2 .dot{background:var(--done)}.lane.block h2 .dot{background:var(--block)}
.lane>h2 .count{margin-left:auto;font-family:var(--mono);color:var(--faint)}
ul{list-style:none;margin:0;padding:5px}li{padding:11px 12px;display:grid;grid-template-columns:auto 1fr;gap:10px;align-items:start}
li+li{border-top:1px solid var(--line)}
.chip{font-family:var(--mono);font-size:9.5px;letter-spacing:.05em;text-transform:uppercase;padding:3px 7px;border-radius:5px;
white-space:nowrap;font-weight:600;margin-top:1px}
.c-run{color:var(--run);background:var(--run-bg)}.c-plan{color:var(--plan);background:var(--plan-bg)}
.c-done{color:var(--done);background:var(--done-bg)}.c-block{color:var(--block);background:var(--block-bg)}
.uri{font-family:var(--mono);font-size:12.5px;color:var(--ink);word-break:break-all}
.desc{color:var(--dim);font-size:12.5px;margin-top:3px}
.meta{color:var(--faint);font-family:var(--mono);font-size:10.5px;margin-top:5px}
.foot{margin-top:22px;color:var(--faint);font-size:12px;font-family:var(--mono);letter-spacing:.02em}
.approve{margin-top:9px;font:600 12px var(--mono);color:#fff;background:var(--block);border:0;
border-radius:7px;padding:7px 12px;cursor:pointer;letter-spacing:.02em}
.approve:hover{filter:brightness(1.08)}.approve:disabled{opacity:.6;cursor:default}
.approve.done{background:var(--done)}.approve.err{background:#c0453a}
@media (max-width:720px){.tiles{grid-template-columns:repeat(2,1fr)}.lanes{grid-template-columns:1fr}}
"""

_LANES = [
    ("now", "run", "Now — running"),
    ("next", "plan", "Next — nxdo plan"),
    ("done", "done", "Done — recent"),
    ("blocked", "block", "Blocked — needs a decision"),
]


def _esc(v: Any) -> str:
    return _html.escape(str(v)) if v is not None else ""


def _item(it: dict, chip_cls: str) -> str:
    chip = _esc(it.get("id") or it.get("tag") or chip_cls)
    # Blocked items get an Approve button: the human unblocks the gate, the server does the rest.
    approve = ""
    if chip_cls == "block":
        approve = (f'<button class="approve" data-uri="{_esc(it.get("uri"))}" '
                   f'onclick="approve(this)">Approve &amp; publish →</button>')
    return (f'<li><span class="chip c-{chip_cls}">{chip}</span><div>'
            f'<div class="uri">{_esc(it.get("uri"))}</div>'
            f'<div class="desc">{_esc(it.get("desc"))}</div>'
            + (f'<div class="meta">{_esc(it.get("who") or "")} {_esc(it.get("meta") or "")}</div>'
               if (it.get("who") or it.get("meta")) else "")
            + approve
            + "</div></li>")


def _lane(key: str, cls: str, title: str, state: dict) -> str:
    items = state.get(key) or []
    rows = "".join(_item(it, cls) for it in items) or '<li><div class="desc">—</div></li>'
    return (f'<section class="lane {cls}"><h2><span class="dot"></span>{title}'
            f'<span class="count">{len(items)}</span></h2><ul>{rows}</ul></section>')


def render_html(state: dict) -> str:
    counts = state.get("counts") or {}
    tiles = "".join(
        f'<div class="tile {cls}"><div class="n">{counts.get(key, 0)}</div>'
        f'<div class="k">{key}</div><div class="bar"></div></div>'
        for key, cls, _ in _LANES)
    lanes = "".join(_lane(key, cls, title, state) for key, cls, title in _LANES)
    gen = _esc(state.get("generated_by") or "nxdo")
    return (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        '<title>ifURI · Autonomous Work</title><style>' + _CSS + '</style></head><body><div class="wrap">'
        '<p class="eyebrow">ifURI · control plane</p>'
        '<h1>Autonomous work — one view</h1>'
        f'<p class="lede">Live state of the background loop ({gen} → koru → goal). Each row is a URI '
        'process; nothing runs that this view can\'t show.</p>'
        f'<section class="tiles">{tiles}</section>'
        f'<div class="lanes">{lanes}</div>'
        '<div class="foot">one URL · any browser · served by the urirun dashboard at '
        'view://work/query/render · regenerated each cycle</div>'
        '</div>'
        '<script>'
        'async function approve(btn){'
        ' btn.disabled=true; const was=btn.textContent; btn.textContent="Publishing…";'
        ' try{'
        '  const r=await fetch("/api/work/approve",{method:"POST",'
        '   headers:{"Content-Type":"application/json"},'
        '   body:JSON.stringify({uri:btn.dataset.uri})});'
        '  const d=await r.json();'
        '  if(d.ok){btn.classList.add("done");'
        '   btn.textContent="Approved — publishing in background";'
        '   btn.title=d.message||"";}'
        '  else{btn.classList.add("err");btn.disabled=false;'
        '   btn.textContent=(d.error||"Failed")+" — retry";}'
        ' }catch(e){btn.classList.add("err");btn.disabled=false;btn.textContent="Error — retry";}'
        '}'
        '</script>'
        '</body></html>'
    )
