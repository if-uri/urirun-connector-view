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
.runs-lane{margin:0 0 15px}
.run-card{border-top:1px solid var(--line);padding:11px 14px}
.run-card:first-child{border-top:0}
.run-head{display:flex;align-items:center;gap:10px;cursor:pointer}
.run-head .uri{flex:1}
.run-when{font-family:var(--mono);font-size:10.5px;color:var(--faint);white-space:nowrap}
.st{font-family:var(--mono);font-size:9.5px;letter-spacing:.05em;text-transform:uppercase;
padding:3px 7px;border-radius:5px;font-weight:600;white-space:nowrap}
.st-running{color:var(--run);background:var(--run-bg);animation:pulse 1.4s ease-in-out infinite}
.st-ok{color:var(--done);background:var(--done-bg)}.st-fail{color:#c0453a;background:rgba(192,69,58,.14)}
.st-done{color:var(--dim);background:var(--plan-bg)}
@keyframes pulse{50%{opacity:.45}}
.run-log{display:none;margin:9px 0 2px;padding:10px 12px;background:var(--ground);border:1px solid var(--line);
border-radius:8px;font:11.5px/1.45 var(--mono);color:var(--dim);max-height:300px;overflow:auto;white-space:pre-wrap;word-break:break-word}
.run-card.open .run-log{display:block}
.run-label{color:var(--dim);font-size:12.5px;margin-top:3px}
.dbg-row{display:flex;align-items:center;gap:9px;margin:14px 0 2px}
.dbg{font:600 11.5px var(--mono);color:var(--dim);background:var(--surface);border:1px solid var(--line);
border-radius:7px;padding:6px 11px;cursor:pointer;letter-spacing:.02em}
.dbg:hover{color:var(--ink);border-color:var(--accent)}
.dbg-status{font:11px var(--mono);color:var(--faint);word-break:break-all}
.cont{border-radius:12px;padding:14px 18px;margin:14px 0 4px;border:1px solid var(--line);display:flex;flex-direction:column;gap:4px}
.cont-big{font:800 18px var(--mono);letter-spacing:.04em}
.cont-sub{font:12px var(--mono);color:var(--dim)}
.cont-action{font:12px var(--mono);color:var(--faint);margin-top:4px;word-break:break-all}
.cont-ok{background:var(--done-bg);border-color:var(--done)}.cont-ok .cont-big{color:var(--done)}
.cont-risk{background:var(--block-bg);border-color:var(--block)}.cont-risk .cont-big{color:var(--block)}
.cont-stopped{background:rgba(192,69,58,.14);border-color:#c0453a}.cont-stopped .cont-big{color:#c0453a}
.koru-live{color:var(--done);font-weight:700}.koru-dead{color:var(--block);font-weight:700}
.koru-last{font:11px var(--mono);color:var(--faint);margin:2px 14px 8px;word-break:break-all}
.tk{display:grid;grid-template-columns:auto auto 1fr auto;gap:9px;align-items:center;padding:8px 14px;border-top:1px solid var(--line);font-size:12.5px}
.tk .tid{font-family:var(--mono);font-size:11px;color:var(--dim)}
.tst{font-family:var(--mono);font-size:9px;letter-spacing:.05em;text-transform:uppercase;padding:2px 6px;border-radius:5px;white-space:nowrap;font-weight:700}
.tst-open{color:var(--plan);background:var(--plan-bg)}.tst-in_progress{color:var(--run);background:var(--run-bg);animation:pulse 1.4s ease-in-out infinite}
.tst-done{color:var(--done);background:var(--done-bg)}.tst-waiting_input,.tst-blocked{color:var(--block);background:var(--block-bg)}.tst-claimed{color:var(--run);background:var(--run-bg)}
.tk .tsrc{font-family:var(--mono);font-size:10px;color:var(--faint);white-space:nowrap}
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
    # Blocked items that DECLARE an action get an Approve button: the human unblocks the
    # gate, the server runs approve.cmd. Items without one are decisions made elsewhere.
    approve = ""
    if chip_cls == "block" and it.get("approve"):
        last_exit = it.get("lastExit")
        label = "Approve &amp; run →" if last_exit is None else "Retry →"
        failed = ("" if last_exit is None else
                  f'<div class="meta">last attempt failed (exit {_esc(last_exit)}) — log in the Runs panel</div>')
        approve = (failed + f'<button class="approve" data-uri="{_esc(it.get("uri"))}" '
                   f'onclick="approve(this)">{label}</button>')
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
        '<div class="dbg-row">'
        '<button class="dbg" onclick="copyState(this)">Kopiuj stan (JSON)</button>'
        '<button class="dbg" onclick="makeSnapshot(this)">Zrzut debug → ticket</button>'
        '<span class="dbg-status" id="dbgstatus"></span></div>'
        '<div id="continuity" class="cont cont-unknown">'
        '<span class="cont-big" id="contbig">CONTINUITY: …</span>'
        '<span class="cont-sub" id="contsub"></span>'
        '<div class="cont-action" id="contaction"></div>'
        '<button class="dbg" id="korubtn" onclick="continueKoru(this)" style="margin-top:8px;align-self:flex-start">▶ Kontynuuj koru</button>'
        '<span class="dbg-status" id="korubtnstatus"></span></div>'
        '<section class="lane run runs-lane" id="queue" hidden><h2><span class="dot"></span>'
        'Autonomia (koru) — <span id="korustate">…</span><span class="count" id="qcount">0</span></h2>'
        '<div class="koru-last" id="korulast"></div><div id="ticketlist"></div></section>'
        f'<section class="tiles">{tiles}</section>'
        '<section class="lane run runs-lane" id="runs" hidden><h2><span class="dot"></span>'
        'Runs — approved processes<span class="count" id="runcount">0</span></h2>'
        '<div id="runlist"></div></section>'
        f'<div class="lanes">{lanes}</div>'
        '<div class="foot">one URL · any browser · served by the urirun dashboard at '
        'view://work/query/render · regenerated each cycle</div>'
        '</div>'
        '<script>'
        'async function approve(btn){'
        ' btn.disabled=true; btn.textContent="Starting…";'
        ' try{'
        '  const r=await fetch("/api/work/approve",{method:"POST",'
        '   headers:{"Content-Type":"application/json"},'
        '   body:JSON.stringify({uri:btn.dataset.uri})});'
        '  const d=await r.json();'
        '  if(d.ok){btn.classList.add("done");'
        '   btn.textContent="Approved — running (see Runs panel)";'
        '   btn.title=d.message||"";loadRuns();}'
        '  else{btn.classList.add("err");btn.disabled=false;'
        '   btn.textContent=(d.error||"Failed")+" — retry";}'
        ' }catch(e){btn.classList.add("err");btn.disabled=false;btn.textContent="Error — retry";}'
        '}'
        'const openRuns=new Set();'
        'function fmtWhen(ts){if(!ts)return"";const s=Math.max(0,(Date.now()/1000)-ts);'
        ' if(s<90)return Math.round(s)+"s ago";if(s<5400)return Math.round(s/60)+"m ago";'
        ' return new Date(ts*1000).toLocaleString();}'
        'function runStatus(r){if(r.running)return["st-running","running"];'
        ' if(r.exit===0)return["st-ok","exit 0"];'
        ' if(r.exit===null||r.exit===undefined)return["st-done","finished"];'
        ' return["st-fail","exit "+r.exit];}'
        'function runCard(r){const card=document.createElement("div");card.className="run-card";'
        ' if(openRuns.has(r.id)||r.running)card.classList.add("open");'
        ' const head=document.createElement("div");head.className="run-head";'
        ' const st=document.createElement("span");const[c,t]=runStatus(r);st.className="st "+c;st.textContent=t;'
        ' const uri=document.createElement("span");uri.className="uri";uri.textContent=r.uri||r.id;'
        ' const when=document.createElement("span");when.className="run-when";when.textContent=fmtWhen(r.started);'
        ' head.append(st,uri,when);card.append(head);'
        ' if(r.label){const l=document.createElement("div");l.className="run-label";l.textContent=r.label;card.append(l);}'
        ' const log=document.createElement("pre");log.className="run-log";'
        ' log.textContent=r.tail||"(no output yet)";card.append(log);'
        ' head.onclick=()=>{card.classList.toggle("open");'
        '  card.classList.contains("open")?openRuns.add(r.id):openRuns.delete(r.id);'
        '  if(card.classList.contains("open"))log.scrollTop=log.scrollHeight;};'
        ' return card;}'
        'async function loadRuns(){try{'
        ' const r=await fetch("/api/work/runs");const d=await r.json();const runs=d.runs||[];'
        ' const sec=document.getElementById("runs");sec.hidden=runs.length===0;'
        ' document.getElementById("runcount").textContent=runs.length;'
        ' const list=document.getElementById("runlist");list.replaceChildren(...runs.map(runCard));'
        ' list.querySelectorAll(".run-card.open .run-log").forEach(l=>l.scrollTop=l.scrollHeight);'
        ' if(runs.some(x=>x.running))clearTimeout(loadRuns._t),loadRuns._t=setTimeout(loadRuns,2500);'
        ' else clearTimeout(loadRuns._t),loadRuns._t=setTimeout(loadRuns,10000);'
        '}catch(e){clearTimeout(loadRuns._t);loadRuns._t=setTimeout(loadRuns,10000);}}'
        'loadRuns();'
        'async function loadStatus(){try{'
        ' const r=await fetch("/api/work/status");const d=await r.json();'
        ' const box=document.getElementById("continuity");const c=d.continuity||"?";'
        ' box.className="cont "+(c==="OK"?"cont-ok":c==="STOPPED"?"cont-stopped":"cont-risk");'
        ' const k=d.koru||{};const t=d.tickets||{};'
        ' document.getElementById("contbig").textContent="CONTINUITY: "+c;'
        ' const seen=k.last_seen_seconds;'
        ' document.getElementById("contsub").textContent='
        '  (k.running?"koru RUNNING":"koru STOPPED")'
        '  +(seen!=null?" · heartbeat "+seen+"s ago":"")'
        '  +" · open "+(t.open||0)+" · in-progress "+(t.in_progress||0)+" · blocked "+(t.blocked||0)+" · done "+(t.done||0)'
        '  +(d.current?(" · now "+d.current.id):(d.next&&d.next[0]?(" · next "+d.next[0].id):""));'
        ' document.getElementById("contaction").textContent=d.suggested_action?("→ "+d.suggested_action):"";'
        ' clearTimeout(loadStatus._t);loadStatus._t=setTimeout(loadStatus,5000);'
        '}catch(e){clearTimeout(loadStatus._t);loadStatus._t=setTimeout(loadStatus,10000);}}'
        'loadStatus();'
        'async function continueKoru(btn){const s=document.getElementById("korubtnstatus");'
        ' btn.disabled=true;s.textContent="uruchamiam koru…";'
        ' try{const r=await fetch("/api/work/koru",{method:"POST",'
        '  headers:{"Content-Type":"application/json"},body:JSON.stringify({lane:"queue"})});'
        '  const d=await r.json();'
        '  s.textContent=d.ok?(d.already_running?"koru już działa":"koru uruchomiony — pętla wznowiona"):("błąd: "+(d.error||"?"));'
        '  loadStatus();'
        ' }catch(e){s.textContent="błąd: "+e;}btn.disabled=false;}'
        'async function loadQueue(){try{'
        ' const r=await fetch("/api/work/queue");const d=await r.json();'
        ' const sec=document.getElementById("queue");sec.hidden=false;'
        ' const k=d.koru||{};'
        ' const st=document.getElementById("korustate");'
        ' st.className=k.running?"koru-live":"koru-dead";'
        ' st.textContent=k.running?"● RUNNING (loop nie stoi)":"○ stopped";'
        ' document.getElementById("qcount").textContent=d.total||0;'
        ' document.getElementById("korulast").textContent=k.last_activity||"";'
        ' const list=document.getElementById("ticketlist");'
        ' list.replaceChildren(...(d.tickets||[]).map(t=>{'
        '  const row=document.createElement("div");row.className="tk";'
        '  const id=document.createElement("span");id.className="tid";id.textContent=t.id||"";'
        '  const stt=document.createElement("span");stt.className="tst tst-"+(t.status||"open");stt.textContent=(t.status||"").replace("_"," ");'
        '  const nm=document.createElement("span");nm.textContent=t.name||"";'
        '  const src=document.createElement("span");src.className="tsrc";src.textContent=t.source||"";'
        '  row.append(id,stt,nm,src);return row;}));'
        ' clearTimeout(loadQueue._t);loadQueue._t=setTimeout(loadQueue,5000);'
        '}catch(e){clearTimeout(loadQueue._t);loadQueue._t=setTimeout(loadQueue,10000);}}'
        'loadQueue();'
        # navigator.clipboard is undefined over plain-HTTP LAN (non-secure context);
        # fall back to a hidden textarea + execCommand so copy still works off localhost.
        'async function copyToClipboard(text){'
        ' if(navigator.clipboard&&window.isSecureContext){'
        '  try{await navigator.clipboard.writeText(text);return true;}catch(e){}}'
        ' const ta=document.createElement("textarea");ta.value=text;'
        ' ta.style.position="fixed";ta.style.left="-9999px";ta.setAttribute("readonly","");'
        ' document.body.appendChild(ta);ta.select();'
        ' let ok=false;try{ok=document.execCommand("copy");}catch(e){ok=false;}'
        ' ta.remove();return ok;}'
        'async function copyState(btn){const st=document.getElementById("dbgstatus");'
        ' btn.disabled=true;st.textContent="pobieram…";'
        ' try{const r=await fetch("/api/work/debug");const d=await r.json();'
        '  const text=JSON.stringify(d.state||d,null,1);'
        '  const ok=await copyToClipboard(text);'
        '  st.textContent=ok?("stan w schowku ("+Math.round(text.length/1024)+" kB JSON)")'
        '   :("skopiuj ręcznie — schowek niedostępny po HTTP");'
        ' }catch(e){st.textContent="błąd: "+e;}btn.disabled=false;}'
        'async function makeSnapshot(btn){const st=document.getElementById("dbgstatus");'
        ' btn.disabled=true;st.textContent="zapisuję zrzut…";'
        ' try{const r=await fetch("/api/work/debug/snapshot",{method:"POST",'
        '  headers:{"Content-Type":"application/json"},body:"{}"});const d=await r.json();'
        '  st.textContent=d.ok?("zrzut: "+d.path+" ("+Math.round((d.bytes||0)/1024)+" kB) — debug://host/snapshot/query/list"):("błąd: "+(d.error||"?"));'
        ' }catch(e){st.textContent="błąd: "+e;}btn.disabled=false;}'
        '</script>'
        '</body></html>'
    )
