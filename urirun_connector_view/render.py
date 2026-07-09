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
.tk{display:grid;grid-template-columns:auto auto 1fr auto auto;gap:9px;align-items:center;padding:8px 14px;border-top:1px solid var(--line);font-size:12.5px}
#activelist .tk{border-top:1px dashed var(--line);padding:4px 8px;font-size:11.5px;background:rgba(90,160,224,.06)}
#active h2 .dot{background:var(--run)}
.tk-act{display:flex;gap:5px;align-items:center;flex-wrap:wrap;justify-content:flex-end}
.tkbtn{font:600 10px var(--mono);color:var(--dim);background:var(--surface);border:1px solid var(--line);border-radius:6px;padding:4px 8px;cursor:pointer;white-space:nowrap}
.tkbtn:hover{color:var(--accent);border-color:var(--accent)}
.tkbtn.primary{color:#fff;background:var(--block);border-color:var(--block)}
.tk-note{font:11px var(--mono);background:var(--ground);color:var(--ink);border:1px solid var(--line);border-radius:5px;padding:3px 6px;width:150px}
.tk-when{font-family:var(--mono);font-size:9.5px;color:var(--faint);white-space:nowrap}
.op-time{font-family:var(--mono);font-size:9.5px;color:var(--faint);text-align:center;margin-top:4px}
.op-llm{display:inline-block;font-family:var(--mono);font-size:9.5px;letter-spacing:.03em;color:var(--plan);
background:var(--plan-bg);border-radius:5px;padding:2px 7px;margin-top:6px}
.op-llm::before{content:"LLM: "}
.tk-wrap{border-top:1px solid var(--line)}.tk-wrap:first-child{border-top:0}
.tk-wrap .tk{border-top:0}
.tk-main{display:flex;flex-wrap:wrap;align-items:baseline;gap:7px}
.tk-name{font-size:12.5px;color:var(--ink);font-weight:500;cursor:pointer;text-decoration:underline}
.tk-name.tkbtn{background:#f0f8ff;border:1px solid #0066cc;color:#0066cc;padding:2px 6px;border-radius:4px}
.tk-name.tkbtn:hover{background:#e0f0ff}
.llmtag{font-family:var(--mono);font-size:8.5px;letter-spacing:.03em;color:var(--plan);background:var(--plan-bg);border-radius:4px;padding:2px 6px}
.nodechip{font-family:var(--mono);font-size:8.5px;color:var(--accent);background:rgba(75,179,166,.12);border-radius:4px;padding:2px 6px}
.nodechip::before{content:"@"}
.schedchip{font-family:var(--mono);font-size:8.5px;color:var(--block);background:var(--block-bg);border-radius:4px;padding:2px 6px}
.schedchip::before{content:"⏱ "}
.klog{background:var(--ground);border:1px solid var(--line);border-radius:8px;margin:5px 12px 12px;max-height:340px;overflow:auto;font:11px/1.55 var(--mono)}
.krow{display:grid;grid-template-columns:auto auto 1fr auto;gap:8px;padding:2px 11px;align-items:baseline}
.kcount{font-size:9px;font-weight:700;color:var(--block);background:var(--block-bg);border-radius:4px;padding:1px 6px;white-space:nowrap}
.kt{color:var(--faint);white-space:nowrap}
.kty{font-size:8px;letter-spacing:.04em;padding:1px 5px;border-radius:4px;white-space:nowrap}
.kty-OBS{color:var(--accent);background:rgba(75,179,166,.12)}
.kty-KORUAUTONOMOUS{color:var(--plan);background:var(--plan-bg)}
.kty-DECISION{color:var(--block);background:var(--block-bg)}
.kty-QUEUE{color:var(--run);background:var(--run-bg)}
.kty-CTRL{color:var(--block);background:var(--block-bg)}
.kty-INFO,.kty-LOG{color:var(--faint);background:var(--surface)}
.ktx{color:var(--dim);word-break:break-all}.ktx.cmd{color:var(--done)}
.klog-filter{display:flex;gap:5px;flex-wrap:wrap;padding:0 12px 6px}
.klf{font:600 9px var(--mono);letter-spacing:.04em;color:var(--dim);background:var(--surface);border:1px solid var(--line);border-radius:5px;padding:3px 8px;cursor:pointer}
.klf.on{color:var(--accent);border-color:var(--accent)}
.krow.loop{background:rgba(192,69,58,.09)}.krow.loop .kcount{color:#fff;background:#c0453a}
.klogstatus{font:600 10px var(--mono);letter-spacing:0;text-transform:none;color:var(--faint);background:var(--surface);border:1px solid var(--line);border-radius:5px;padding:2px 7px;white-space:nowrap}
.klogstatus.live{color:var(--done);border-color:var(--done);background:var(--done-bg)}
.klogstatus.stale,.klogstatus.stopped,.klogstatus.missing,.klogstatus.unavailable{color:var(--block);border-color:var(--block);background:var(--block-bg)}
.wd{border-radius:12px;padding:12px 16px;margin:14px 0 4px;border:1px solid #c0453a;background:rgba(192,69,58,.1);display:none}
.wd.on{display:block}
.wd h3{margin:0 0 8px;font:800 13px var(--mono);color:#c0453a;letter-spacing:.03em}
.wd-item{display:grid;grid-template-columns:auto 1fr auto;gap:11px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}
.wd-item:first-of-type{border-top:0}
.wd-id{font-family:var(--mono);font-size:12px;color:var(--ink);white-space:nowrap}
.wd-cat{font:700 9px var(--mono);text-transform:uppercase;padding:2px 7px;border-radius:4px;color:#fff;background:#c0453a}
.wd-rc{font-size:11.5px;color:var(--dim);margin-top:3px}
.wd-fix{font:600 11px var(--mono);color:#fff;background:#c0453a;border:0;border-radius:7px;padding:7px 12px;cursor:pointer;white-space:nowrap}
.wd-fix:disabled{opacity:.5}
.gaps{border-radius:12px;padding:12px 16px;margin:10px 0 4px;border:1px solid var(--block);background:var(--block-bg);display:none}
.gaps.on{display:block}
.gaps h3{margin:0 0 8px;font:800 13px var(--mono);color:var(--block);letter-spacing:.03em}
.gap-sys{font-family:var(--mono);font-size:11.5px;color:var(--ink);padding:2px 0}.gap-sys b{color:var(--block)}
.gap-item{display:grid;grid-template-columns:auto auto 1fr;gap:10px;align-items:baseline;padding:5px 0;border-top:1px solid var(--line);font-size:11.5px}
.gap-item:first-of-type{border-top:0}.gap-id{font-family:var(--mono);color:var(--ink);white-space:nowrap}
.gap-rdy{font:700 8.5px var(--mono);text-transform:uppercase;padding:2px 6px;border-radius:4px;white-space:nowrap}
.gap-rdy.no{color:#fff;background:var(--block)}.gap-rdy.yes{color:#fff;background:var(--done)}
.gap-next{color:var(--dim)}
.grants{border-radius:12px;padding:12px 16px;margin:10px 0 4px;border:1px solid var(--done);background:var(--done-bg)}
.grants h3{margin:0 0 8px;font:800 13px var(--mono);color:var(--done);letter-spacing:.03em}
.grants-bar{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:0 0 10px}
.grant-btn{font:600 11px var(--mono);color:#fff;background:var(--done);border:0;border-radius:7px;padding:6px 12px;cursor:pointer;white-space:nowrap}
.grant-btn:hover{filter:brightness(1.08)}.grant-btn:disabled{opacity:.55;cursor:default}
.grant-btn.outline{color:var(--done);background:var(--surface);border:1px solid var(--done)}
.grant-btn.danger{color:#fff;background:#c0453a}
.grants-count{font:600 10px var(--mono);color:var(--dim);margin-left:auto}
.grants-path{font:10px var(--mono);color:var(--faint);margin:0 0 8px;word-break:break-all}
.grants-empty{font:11.5px var(--mono);color:var(--dim);padding:4px 0;display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.grant-item{display:grid;grid-template-columns:auto 1fr auto auto;gap:10px;align-items:center;padding:7px 0;border-top:1px solid var(--line);font-size:11.5px}
.grant-item:first-of-type{border-top:0}
.grant-key{font-family:var(--mono);font-size:12px;color:var(--ink);font-weight:600}
.grant-meta{font-size:11px;color:var(--dim)}
.grant-when{font-family:var(--mono);font-size:9.5px;color:var(--faint);white-space:nowrap}
.grant-rev{font:600 10px var(--mono);color:#fff;background:#c0453a;border:0;border-radius:6px;padding:5px 10px;cursor:pointer;white-space:nowrap}
.grant-rev:hover{filter:brightness(1.08)}
.grants-sub{margin-top:10px;padding-top:8px;border-top:1px dashed var(--line)}
.grants-sub h4{margin:0 0 6px;font:700 10px var(--mono);color:var(--dim);letter-spacing:.08em;text-transform:uppercase}
.grantchip{font-family:var(--mono);font-size:8.5px;color:var(--done);background:var(--done-bg);border:1px solid var(--done);border-radius:4px;padding:2px 6px}
.dt-row{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;margin:3px 0;padding:3px 4px;border-radius:6px;background:rgba(255,255,255,.02)}
.dt-row:hover{background:rgba(164,147,214,.12)}
.dt-badge{font-family:var(--mono);font-size:9px;padding:1px 5px;border-radius:3px;border:1px solid #a493d6;background:rgba(164,147,214,.2);color:#d4c7f0;white-space:nowrap}
.dt-backing{font-size:9px;padding:1px 6px;border-radius:999px;white-space:nowrap}
.dt-backing.real{background:#1e3a2f;color:#6ee7b7;border:1px solid #57b98a}
.dt-backing.sim{background:#2a2438;color:#c4b5e2;border:1px solid #a493d6}
.dt-backing.human{background:#1f2a3a;color:#9ec1e3;border:1px solid #5aa0e0}
.comp-chip{font-size:8px;background:var(--surface);border:1px solid var(--line);padding:0 4px;border-radius:3px;color:var(--dim);margin-right:2px}
.dt-mode{font-size:8px}
.loop{border-radius:12px;padding:12px 16px;margin:10px 0 4px;border:1px solid var(--accent);background:rgba(75,179,166,.09);display:none}
.loop.on{display:block}
.loop h3{margin:0 0 8px;font:800 13px var(--mono);color:var(--accent);letter-spacing:.03em;display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.loop-run{font:600 11px var(--mono);color:#fff;background:var(--accent);border:0;border-radius:7px;padding:6px 12px;cursor:pointer;margin-left:auto}
.loop-run:disabled{opacity:.5}
.loop-auto{font:11px var(--mono);color:var(--dim);display:flex;align-items:center;gap:4px;cursor:pointer}
.loop-item{display:grid;grid-template-columns:auto auto 1fr;gap:10px;align-items:baseline;padding:4px 0;border-top:1px solid var(--line);font-size:11.5px}
.loop-item:first-of-type{border-top:0}
.loop-act{font:700 8.5px var(--mono);text-transform:uppercase;padding:2px 6px;border-radius:4px;white-space:nowrap}
.loop-act.safe{color:#fff;background:var(--done)}.loop-act.repo-change{color:#fff;background:#c0453a}.loop-act.report{color:var(--dim);background:var(--surface)}
.loop-why{color:var(--dim)}.loop-st{font:11px var(--mono);color:var(--faint);margin-top:6px;display:block}
.tk-sub{padding:0 14px 9px 14px;font-family:var(--mono);font-size:10.5px;color:var(--faint);cursor:pointer}
.tk-sub:hover{color:var(--accent)}.tk-sub b{color:var(--dim);font-weight:400}
.modal{position:fixed;inset:0;background:rgba(0,0,0,.5);display:none;align-items:flex-start;justify-content:center;z-index:50;padding:40px 16px;overflow:auto}
.modal.open{display:flex}
.modal-card{background:var(--surface);border:1px solid var(--line);border-radius:12px;max-width:760px;width:100%;padding:20px 22px;color:var(--ink)}
.modal-card h3{margin:0 0 10px;font-family:var(--mono);font-size:15px;color:var(--ink)}
.modal-x{float:right;cursor:pointer;color:var(--faint);font-size:20px;border:0;background:0;line-height:1}
.hist-head{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
.hist-head h3{margin:0;color:var(--ink)}
.hist-close{font-size:18px;border:0;background:transparent;color:var(--dim);cursor:pointer;line-height:1;padding:0 4px}
.hist-close:hover{color:var(--ink)}
.hist-tabs{display:flex;gap:8px;margin-bottom:12px;flex-wrap:wrap}
.hist-tab{font:11px var(--mono);padding:4px 10px;background:var(--ground);color:var(--ink);border:1px solid var(--line);border-radius:5px;cursor:pointer}
.hist-tab.active{background:var(--line);color:var(--ink)}
#hist-content{color:var(--ink);font-size:12.5px;line-height:1.5}
#hist-content h4{margin:0 0 8px;font:700 12px var(--mono);color:var(--ink)}
.hist-empty{color:var(--dim);padding:6px 0 4px}
.hist-trace{margin-bottom:10px;border:1px solid var(--line);border-radius:6px;background:var(--ground);overflow:hidden}
.hist-trace.user{background:var(--run-bg)}
.hist-trace-hdr{padding:4px 8px;background:var(--surface);border-bottom:1px solid var(--line);font-weight:700;font-size:11px;color:var(--ink)}
.hist-trace-hdr .when{font-weight:400;color:var(--faint);font-size:9.5px}
.hist-block{padding:4px 8px;color:var(--ink)}
.hist-hint{font-weight:400;color:var(--faint)}
.hist-pre{cursor:pointer;font-size:8.5px;white-space:pre-wrap;max-height:80px;overflow:auto;background:var(--surface);color:var(--ink);margin:2px 0;padding:4px;border:1px solid var(--line)}
.hist-pre.resp{max-height:120px}
.hist-events-pre{font-size:9px;max-height:280px;overflow:auto;background:var(--ground);color:var(--ink);padding:8px;border:1px solid var(--line)}
.hist-img-cap{font-size:7px;color:var(--dim);word-break:break-all}
.hist-imgs{display:flex;gap:4px;flex-wrap:wrap;margin-top:4px}
.hist-imgs img{max-width:140px;max-height:90px;border:1px solid var(--line);border-radius:2px}
.hist-imgs-lg{display:flex;gap:8px;flex-wrap:wrap}
.hist-imgs-lg img{max-width:260px;max-height:180px;border:1px solid var(--line)}
.proc-list{margin:6px 0 14px;max-height:280px;overflow:auto;border:1px solid var(--line);border-radius:8px}
.proc-row{display:grid;grid-template-columns:auto auto 1fr;gap:9px;padding:6px 10px;border-top:1px solid var(--line);font-family:var(--mono);font-size:11px}
.proc-row:first-child{border-top:0}.proc-row .pt{color:var(--faint)}.proc-row .pl{color:var(--accent);white-space:nowrap}.proc-row .pd{color:var(--dim);word-break:break-all}
.edit-grid{display:grid;gap:9px;margin-top:6px}
.edit-grid label{font-family:var(--mono);font-size:10px;color:var(--dim);letter-spacing:.06em;text-transform:uppercase;display:block;margin-bottom:3px}
.edit-grid input,.edit-grid textarea{width:100%;font:12px var(--mono);background:var(--ground);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:7px 9px}
.edit-grid input:focus,.edit-grid textarea:focus{outline:0;border-color:var(--accent)}
.edit-save{margin-top:6px;font:600 12px var(--mono);color:#fff;background:var(--done);border:0;border-radius:7px;padding:8px 14px;cursor:pointer}
.modal-status{font-family:var(--mono);font-size:11px;color:var(--faint);margin-left:10px}
.edit-hint{font-family:var(--mono);font-size:10px;color:var(--faint);margin:10px 0 2px}
.cron-cal{display:flex;gap:8px;overflow-x:auto;padding:9px 12px}
.cal-day{min-width:132px;background:var(--ground);border:1px solid var(--line);border-radius:8px;padding:8px 9px}
.cal-day h4{margin:0 0 5px;font:600 10px var(--mono);color:var(--dim);letter-spacing:.05em}
.cal-ev{font-family:var(--mono);font-size:10.5px;color:var(--ink);padding:3px 0;border-top:1px solid var(--line)}
.cal-ev:first-of-type{border-top:0}.cal-ev .ct{color:var(--accent)}
.cron-row{display:grid;grid-template-columns:auto 1fr auto;gap:10px;align-items:center;padding:7px 12px;border-top:1px solid var(--line);font-family:var(--mono);font-size:11px}
.cron-row .csch{color:var(--block);white-space:nowrap}.cron-row .ccmd{color:var(--dim);word-break:break-all}
.cron-add{display:flex;gap:6px;flex-wrap:wrap;padding:11px 12px;align-items:center}
.cron-add input{font:11.5px var(--mono);background:var(--ground);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:6px 9px}
.cron-add input:focus{outline:0;border-color:var(--accent)}
.cron-add .csi{flex:0 0 160px}.cron-add .cci{flex:1;min-width:200px}
.cron-add button{font:600 11.5px var(--mono);color:#fff;background:var(--accent);border:0;border-radius:6px;padding:7px 13px;cursor:pointer}
.tk .tid{font-family:var(--mono);font-size:11px;color:var(--dim)}
.tst{font-family:var(--mono);font-size:9px;letter-spacing:.05em;text-transform:uppercase;padding:2px 6px;border-radius:5px;white-space:nowrap;font-weight:700}
.tst-open{color:var(--plan);background:var(--plan-bg)}.tst-in_progress{color:var(--run);background:var(--run-bg);animation:pulse 1.4s ease-in-out infinite}
.tst-done{color:var(--done);background:var(--done-bg)}.tst-waiting_input,.tst-blocked{color:var(--block);background:var(--block-bg)}.tst-claimed{color:var(--run);background:var(--run-bg)}
/* Long-term autonomy: granted tickets (human decision remembered) get distinct styling even if planfile status is still blocked */
.tst-granted{border:1px solid var(--done);box-shadow:0 0 0 1px rgba(87,185,138,.3) inset}
.tst-granted.tst-blocked,.tst-granted.tst-waiting_input{color:#166534;background:#d1fae5}
.tst-granted.tst-open{color:var(--done);background:var(--done-bg)}
.tk .tsrc{font-family:var(--mono);font-size:10px;color:var(--faint);white-space:nowrap}
@media (max-width:720px){.tiles{grid-template-columns:repeat(2,1fr)}.lanes{grid-template-columns:1fr}}
.ops-lane{margin:0 0 15px}
.op{border-top:1px solid var(--line);padding:12px 14px;display:grid;grid-template-columns:1fr auto;gap:12px;align-items:start}
.op:first-child{border-top:0}
.op .otitle{font-weight:600;font-size:13px}
.op .ouri{font-family:var(--mono);font-size:11px;color:var(--accent);margin-top:4px;word-break:break-all}
.op .odesc{color:var(--dim);font-size:12.5px;margin-top:3px}
.op .ocmd{font-family:var(--mono);font-size:11.5px;color:var(--dim);margin-top:5px;word-break:break-all;white-space:pre-wrap}
.op-btns{display:flex;flex-direction:column;gap:6px;align-items:stretch}
.op-btns button{font:600 11.5px var(--mono);border:0;border-radius:7px;padding:7px 12px;cursor:pointer;white-space:nowrap}
.op-confirm{color:#fff;background:var(--done)}
.op-reject{color:var(--dim);background:var(--surface);border:1px solid var(--line)}
.op-btns button:disabled{opacity:.5;cursor:default}
.op-st{font-family:var(--mono);font-size:9.5px;letter-spacing:.05em;text-transform:uppercase;padding:3px 7px;border-radius:5px;font-weight:600;white-space:nowrap;text-align:center}
.ost-running{color:var(--run);background:var(--run-bg);animation:pulse 1.4s ease-in-out infinite}
.ost-done{color:var(--done);background:var(--done-bg)}.ost-failed{color:#c0453a;background:rgba(192,69,58,.14)}
.ost-rejected{color:var(--faint);background:var(--plan-bg)}
.ulog{padding:5px}
.ue{display:grid;grid-template-columns:auto auto 1fr;gap:9px;align-items:baseline;padding:8px 12px;border-top:1px solid var(--line)}
.ue:first-child{border-top:0}
.ust{width:8px;height:8px;border-radius:50%;background:var(--faint);align-self:center}
.ust-ok{background:var(--done)}.ust-degraded{background:var(--block)}.ust-fail{background:#c0453a}
.ucat{font-family:var(--mono);font-size:9px;letter-spacing:.05em;text-transform:uppercase;color:var(--faint)}
.uuri{font-family:var(--mono);font-size:11.5px;color:var(--ink);word-break:break-all}
.unar{color:var(--dim);font-size:11.5px;margin-top:2px}
.sh-io{background:var(--ground);border:1px solid var(--line);border-radius:8px;font:11.5px/1.5 var(--mono);color:var(--ink);padding:10px 12px;max-height:340px;overflow:auto;white-space:pre-wrap;word-break:break-word;margin:5px 10px 10px}
.sh-form{display:flex;gap:8px;padding:0 10px 13px}
.sh-form .prompt{font-family:var(--mono);color:var(--accent);align-self:center}
.sh-form input{flex:1;font:12.5px var(--mono);background:var(--ground);color:var(--ink);border:1px solid var(--line);border-radius:7px;padding:8px 10px}
.sh-form input:focus{outline:0;border-color:var(--accent)}
.sh-form button{font:600 12px var(--mono);color:#fff;background:var(--accent);border:0;border-radius:7px;padding:8px 14px;cursor:pointer}
.sig-form{display:flex;gap:6px;flex-wrap:wrap;padding:10px 12px}
.sig-form input{font:11.5px var(--mono);background:var(--ground);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:6px 9px}
.sig-form .sto{flex:0 0 150px}.sig-form .smsg{flex:1;min-width:200px}
.sig-form button{font:600 11.5px var(--mono);color:#fff;background:var(--accent);border:0;border-radius:6px;padding:6px 13px;cursor:pointer}
.sig-msg{display:grid;grid-template-columns:1fr auto auto;gap:10px;align-items:baseline;padding:6px 12px;border-top:1px solid var(--line);font-size:11.5px}
.sig-msg .sm{color:var(--ink)}.sig-msg .sto2{font-family:var(--mono);font-size:10px;color:var(--accent)}
.sig-del{font:600 9px var(--mono);color:var(--dim);background:transparent;border:1px solid var(--line);border-radius:5px;padding:2px 7px;cursor:pointer}
.where-meta{padding:8px 12px;font:11.5px var(--mono);color:var(--ink);display:flex;flex-wrap:wrap;gap:6px 16px}
.where-meta b{color:var(--accent)}
.where-view{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1fr);gap:10px;padding:0 12px 12px}
.where-shot{position:relative;border:1px solid var(--line);border-radius:8px;overflow:hidden;background:var(--ground)}
.where-shot img{display:block;width:100%;height:auto}
.where-shotwarn{position:absolute;top:6px;left:6px;right:6px;font:600 10.5px var(--mono);padding:5px 8px;border-radius:6px;background:rgba(200,60,60,.92);color:#fff}
.where-wins{font:11px var(--mono);color:var(--dim);max-height:340px;overflow:auto}
.where-wins .ww{padding:4px 8px;border-bottom:1px solid var(--line)}
.where-wins .ww.fg{color:var(--accent)}
.copybtn{font:600 9.5px var(--mono);letter-spacing:.05em;color:var(--dim);background:transparent;
border:1px solid var(--line);border-radius:6px;padding:3px 8px;cursor:pointer;margin-left:8px}
.copybtn:hover{color:var(--accent);border-color:var(--accent)}.copybtn:disabled{opacity:.6;cursor:default}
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
        '<button class="dbg" onclick="refreshAll()">↻ Odśwież panel</button>'
        '<button class="dbg" onclick="scrollToGrants()">✓ Granty odblokowania</button>'
        '<button class="dbg" onclick="copyPanel(this)">Kopiuj cały panel (JSON)</button>'
        '<button class="dbg" onclick="copyState(this)">Kopiuj stan (JSON)</button>'
        '<button class="dbg" onclick="makeSnapshot(this)">Zrzut debug → ticket</button>'
        '<span class="dbg-status" id="dbgstatus"></span></div>'
        '<div id="continuity" class="cont cont-unknown">'
        '<span class="cont-big" id="contbig">CONTINUITY: …</span>'
        '<span class="cont-sub" id="contsub"></span>'
        '<div class="cont-action" id="contaction"></div>'
        '<button class="dbg" id="korubtn" onclick="continueKoru(this)" style="margin-top:8px;align-self:flex-start">▶ Kontynuuj koru</button>'
        '<span class="dbg-status" id="korubtnstatus"></span></div>'
        '<div class="grants" id="grants"><h3>✓ Trwałe odblokowania — typy zadań auto-przepuszczane</h3>'
        '<div class="grants-bar">'
        '<button class="grant-btn" onclick="loadUnblocks(true)">↻ Odśwież</button>'
        '<button class="grant-btn outline" onclick="copyLedgerPath()">📋 Ścieżka ledgera</button>'
        '<button class="grant-btn outline" onclick="scrollToQueue()">▶ Kolejka ticketów</button>'
        '<button class="grant-btn outline" onclick="copyEndpoint(\'/api/work/unblocks\',\'\',this)">JSON</button>'
        '<span class="grants-count" id="grants-count"></span></div>'
        '<div class="grants-path" id="grants-path"></div>'
        '<div id="grants-types"></div>'
        '<div class="grants-sub" id="grants-tickets-wrap" hidden><h4>Per ticket (legacy)</h4>'
        '<div id="grants-tickets"></div></div>'
        '<span class="dbg-status" id="grants-status"></span></div>'
        '<div class="grants" id="digital-twin" style="border-color:#a493d6;background:rgba(164,147,214,.08)"><h3>🧬 Digital Twin — osoby i kompetencje <span style="font-size:9px;font-weight:400;color:#a493d6">(🖥️ real node / 🧬 wirtualny twin • inne komponenty)</span></h3>'
        '<div id="dt-persons" style="font-size:11px"></div>'
        '<span class="dbg-status" id="dt-status"></span></div>'
        '<div class="wd" id="watchdog"><h3>🛡 Watchdog — wykryte zapętlenia</h3>'
        '<div id="wd-list"></div><span class="dbg-status" id="wd-status"></span></div>'
        '<div class="gaps" id="gaps"><h3>🔍 Luki — czego brakuje do autonomii</h3>'
        '<div id="gaps-sys"></div><div id="gaps-list"></div></div>'
        '<div class="loop" id="loop"><h3>🔄 Pętla korekcyjna — plan autonomicznej reakcji'
        '<label class="loop-auto"><input type="checkbox" id="loop-auto"> auto-agent (zmienia repo)</label>'
        '<button class="loop-run" onclick="runLoopCycle(this)">▶ Uruchom cykl</button></h3>'
        '<div id="loop-list"></div><span class="loop-st" id="loop-st"></span></div>'
        '<section class="lane run runs-lane" id="korulog" hidden><h2><span class="dot"></span>'
        'Na żywo — koru (realne komendy URI)<span class="klogstatus" id="klogstatus"></span>'
        '<span class="count" id="klogcount">0</span>'
        '<button class="copybtn" onclick="copyEndpoint(\'/api/work/koru-log\',\'lines\',this)">JSON</button></h2>'
        '<div class="klog-filter">'
        '<button class="klf on" data-f="all" onclick="koruToggle(\'all\',this)">wszystko</button>'
        '<button class="klf" data-f="cmd" onclick="koruToggle(\'cmd\',this)">$ komendy</button>'
        '<button class="klf" data-f="KORUAUTONOMOUS" onclick="koruToggle(\'KORUAUTONOMOUS\',this)">koru</button>'
        '<button class="klf" data-f="OBS" onclick="koruToggle(\'OBS\',this)">obs</button>'
        '<button class="klf" data-f="DECISION" onclick="koruToggle(\'DECISION\',this)">decyzje</button>'
        '<button class="klf" data-f="QUEUE" onclick="koruToggle(\'QUEUE\',this)">queue</button>'
        '<button class="klf" data-f="INFO" onclick="koruToggle(\'INFO\',this)">info</button>'
        '<button class="klf" data-f="loop" onclick="koruToggle(\'loop\',this)">⚠ zapętlone</button></div>'
        '<div class="klog" id="kloglist"></div></section>'
        '<section class="lane run runs-lane" id="queue" hidden><h2><span class="dot"></span>'
        'Autonomia (koru) — <span id="korustate">…</span><span class="count" id="qcount">0</span><span id="qgranted" style="font-size:0.8em;color:var(--done);margin-left:6px"></span>'
        '<button class="copybtn" onclick="copyEndpoint(\'/api/work/queue\',\'\',this)">JSON</button></h2>'
        '<div class="cron-add"><input class="cci" id="nt-name" '
        'placeholder="nowy ticket, np. Stwórz wiadomość na LinkedIn" '
        'onkeydown="if(event.key===\'Enter\')ticketCreate()">'
        '<button onclick="ticketCreate()">Utwórz ticket</button>'
        '<button onclick="archiveAllDone()" style="margin-left:8px">Archiwizuj zakończone</button>'
        '<label style="margin-left:8px;font-size:11px"><input type="checkbox" id="showArchived" onchange="loadQueue()"> Pokaż zarchiwizowane</label></div>'
        '<div class="koru-last" id="korulast"></div><div id="ticketlist"></div></section>'
        '<section class="lane run runs-lane" id="active"><h2><span class="dot"></span>Simultaneously running <span class="count" id="activecount">0</span><button class="copybtn" onclick="copyEndpoint(\'/api/work/active\',\'\',this)">JSON</button></h2><div id="activelist"></div></section>'
        '<section class="lane plan ops-lane" id="ops" hidden><h2><span class="dot"></span>'
        'Operacje do zatwierdzenia<span class="count" id="opcount">0</span>'
        '<button class="copybtn" onclick="copyEndpoint(\'/api/work/ops\',\'ops\',this)">JSON</button></h2>'
        '<div id="oplist"></div></section>'
        f'<section class="tiles">{tiles}</section>'
        '<section class="lane run runs-lane" id="runs" hidden><h2><span class="dot"></span>'
        'Runs — approved processes<span class="count" id="runcount">0</span>'
        '<button class="copybtn" onclick="copyEndpoint(\'/api/work/runs\',\'runs\',this)">JSON</button></h2>'
        '<div id="runlist"></div></section>'
        '<section class="lane run runs-lane" id="urilog" hidden><h2><span class="dot"></span>'
        'Logi URI — co robi urirun<span class="count" id="ulogcount">0</span>'
        '<button class="copybtn" onclick="copyEndpoint(\'/api/work/uri-log\',\'events\',this)">JSON</button></h2>'
        '<div class="ulog" id="uloglist"></div></section>'
        '<section class="lane runs-lane" id="shell"><h2><span class="dot"></span>Konsola shell</h2>'
        '<pre class="sh-io" id="shout">urirun operator shell — polecenie uruchamiane w katalogu projektu. Enter startuje.\n</pre>'
        '<form class="sh-form" id="shform"><span class="prompt">$</span>'
        '<input id="shcmd" placeholder="git status  ·  curl -s ...:8765/health  ·  ps aux | grep koru" '
        'autocomplete="off" spellcheck="false"><button type="submit">Uruchom</button></form></section>'
        '<section class="lane runs-lane" id="cron" hidden><h2><span class="dot"></span>'
        'Harmonogram — kalendarz i cron<span class="count" id="croncount">0</span>'
        '<button class="copybtn" onclick="cronExport(\'ics\',\'rrule\')">.ics</button>'
        '<button class="copybtn" onclick="cronExport(\'ics\',\'events\')">.ics zdarzenia</button>'
        '<button class="copybtn" onclick="cronExport(\'gcsv\',\'\')">Google CSV</button></h2>'
        '<div id="cron-cal"></div><div id="cron-list"></div>'
        '<div class="cron-add"><input class="csi" id="cron-sch" placeholder="codziennie 08:00  /  0 8 * * *">'
        '<input class="cci" id="cron-cmd" placeholder="polecenie, np. venv/bin/python examples/ifuri-033-email-spam/run_local.py">'
        '<input id="cron-lbl" placeholder="etykieta">'
        '<button onclick="cronAdd()">Dodaj wpis</button>'
        '<span class="modal-status" id="cron-status"></span></div></section>'
        '<section class="lane runs-lane" id="where">'
        '<h2><span class="dot"></span>📍 Gdzie jestem / co robię'
        '<button class="copybtn" style="margin-left:auto" onclick="loadWhere()">↻ odśwież</button></h2>'
        '<div id="where-meta" class="where-meta">ładowanie…</div>'
        '<div class="where-view"><div class="where-shot"><img id="where-img" alt="zrzut ekranu węzła">'
        '<div class="where-shotwarn" id="where-shotwarn"></div></div>'
        '<div class="where-wins" id="where-wins"></div></div></section>'
        '<section class="lane runs-lane" id="signal" hidden><h2><span class="dot"></span>'
        '📱 Signal — outbox<span class="count" id="sigcount">0</span></h2>'
        '<div class="sig-form"><input class="sto" id="sig-to" placeholder="odbiorca (+48… / grupa)">'
        '<input class="smsg" id="sig-msg" placeholder="treść wiadomości">'
        '<button onclick="sigSend()">Wyślij ▸</button><span class="modal-status" id="sig-status"></span></div>'
        '<div id="sig-list"></div></section>'
        f'<div class="lanes">{lanes}</div>'
        '<div class="foot">one URL · any browser · served by the urirun dashboard at '
        'view://work/query/render · regenerated each cycle</div>'
        '</div>'
        '<div class="modal" id="tkmodal" onclick="if(event.target===this)closeTkModal()">'
        '<div class="modal-card"><button class="modal-x" onclick="closeTkModal()">×</button>'
        '<div id="tkmodal-body"></div></div></div>'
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
        'window._grantKeys=new Set();window._grantTickets=new Set();window._ledgerPath="";'
        'function scrollToGrants(){document.getElementById("grants")?.scrollIntoView({behavior:"smooth",block:"start"});}'
        'function scrollToQueue(){document.getElementById("queue")?.scrollIntoView({behavior:"smooth",block:"start"});}'
        'function refreshAll(){loadStatus();loadQueue();loadUnblocks();loadRuns();loadOps();loadUriLog();'
        ' loadWatchdog();loadGaps();loadLoop();loadKoruLog();loadActive();loadDigitalTwin();}'
        'async function copyLedgerPath(){const st=document.getElementById("grants-status");'
        ' const p=window._ledgerPath||document.getElementById("grants-path").textContent.replace(/^plik:\\s*/,"");'
        ' if(!p){st.textContent="brak ścieżki ledgera";return;}'
        ' const ok=await copyToClipboard(p);st.textContent=ok?("skopiowano: "+p):("ścieżka: "+p);}'
        'function ticketGrantHit(t){if(!t||!window._grantKeys)return null;'
        ' if(window._grantTickets.has(t.id))return t.id;'
        ' for(const lab of (t.labels||[])){const l=String(lab).toLowerCase();'
        '  if(window._grantKeys.has(l))return l;'
        '  if(l.startsWith("waiting:")){const g="wait-gate:waiting_"+l.split(":")[1];if(window._grantKeys.has(g))return g;}}'
        ' return null;}'
        'function grantRow(g,revokeKind){const row=document.createElement("div");row.className="grant-item";'
        ' const key=document.createElement("span");key.className="grant-key";'
        '  key.textContent=g.key||g.ticket||"?";'
        ' const meta=document.createElement("span");meta.className="grant-meta";'
        '  meta.textContent=(g.ticket?("z "+g.ticket+" · "):"")+(g.action?("akcja "+g.action+" · "):"")'
        '   +(g.note||g.by||"");'
        ' const when=document.createElement("span");when.className="grant-when";'
        '  when.textContent=g.unblocked_at?fmtWhen(g.unblocked_at):"";'
        ' const rev=document.createElement("button");rev.className="grant-rev";rev.textContent="Cofnij";'
        '  rev.onclick=()=>revokeGrant(g.key||g.ticket,revokeKind);'
        ' row.append(key,meta,when,rev);return row;}'
        'async function revokeGrant(key,kind){const st=document.getElementById("grants-status");'
        ' if(!confirm("Cofnąć trwałe odblokowanie "+key+"?"))return;'
        ' st.textContent="cofam "+key+"…";'
        ' try{const r=await fetch("/api/work/unblocks",{method:"POST",'
        '  headers:{"Content-Type":"application/json"},'
        '  body:JSON.stringify({action:kind||"revoke",key})});'
        '  const d=await r.json();st.textContent=d.ok?("cofnięto "+(d.revoked||key)):("błąd: "+(d.error||"?"));'
        '  loadUnblocks();loadQueue();'
        ' }catch(e){st.textContent="błąd: "+e;}}'
        'async function loadUnblocks(andQueue){try{'
        ' const d=await(await fetch("/api/work/unblocks")).json();'
        ' window._ledgerPath=d.ledger||"";'
        ' document.getElementById("grants-path").textContent=d.ledger?("plik: "+d.ledger):"";'
        ' window._grantKeys=new Set((d.types||[]).map(g=>(g.key||"").trim()).filter(Boolean));'
        ' window._grantTickets=new Set((d.tickets||[]).map(g=>(g.ticket||g.key||"").trim()).filter(Boolean));'
        ' const types=document.getElementById("grants-types");types.textContent="";'
        ' const tks=(d.types||[]);const legacy=(d.tickets||[]);'
        ' const cnt=document.getElementById("grants-count");'
        ' cnt.textContent=(tks.length?(tks.length+" typów"):"")+(legacy.length?((tks.length?" · ":"")+legacy.length+" ticketów"):"")'
        '  ||"brak grantów";'
        ' if(!tks.length){const e=document.createElement("div");e.className="grants-empty";'
        '  const msg=document.createElement("span");'
        '  msg.textContent="Brak grantów per typ — Odblokuj ticket w kolejce (zapisze też klucze waiting/action).";'
        '  const b=document.createElement("button");b.className="grant-btn";b.textContent="▶ Idź do kolejki";'
        '  b.onclick=scrollToQueue;e.append(msg,b);types.append(e);}'
        ' else types.append(...tks.map(g=>grantRow(g,"revoke")));'
        ' const tw=document.getElementById("grants-tickets-wrap");const tl=document.getElementById("grants-tickets");'
        ' tl.textContent="";'
        ' tw.hidden=!legacy.length;'
        ' if(legacy.length)tl.append(...legacy.map(g=>grantRow(g,"revoke-ticket")));'
        ' if(andQueue)loadQueue();'
        ' clearTimeout(loadUnblocks._t);loadUnblocks._t=setTimeout(()=>loadUnblocks(false),15000);'
        '}catch(e){clearTimeout(loadUnblocks._t);loadUnblocks._t=setTimeout(()=>loadUnblocks(false),20000);}}'
        'loadUnblocks(true);'
        'async function loadDigitalTwin(){try{'
        ' const r=await fetch("/api/work/persons");const d=await r.json();'
        ' const dt=d.persons||[];'
        ' const el=document.getElementById("dt-persons");el.textContent="";'
        ' if(!dt.length){el.textContent="brak definicji digital persons";return;}'
        ' const now = Date.now()/1000;'
        ' dt.forEach(p=>{'
        '  const row=document.createElement("div");row.className="dt-row";'
        '  const isEn = (p._is_enabled !== false) && (p.enabled !== false) && (!p.disabled_until || (typeof p.disabled_until==="number"? p.disabled_until < now : true));'
        '  const typ = (p.type==="human"?"👤":"🤖");'
        '  const b=document.createElement("span");b.className="dt-badge";b.style.background= isEn ? "rgba(164,147,214,.35)" : "#555"; b.textContent=typ+" "+p.id;'
        '  const n=document.createElement("span");n.style.fontWeight="600";n.textContent=" "+(p.name||"");'
        '  /* NOWE: wyraźne rozróżnienie wirtualny DT vs rzeczywisty node */'
        '  const backing = p.backing || (p.mode==="sim" ? "virtual-twin" : (p.type==="human"?"human":"real-node"));'
        '  const backEl = document.createElement("span");'
        '  if(backing==="real-node"){ backEl.className="dt-backing real"; backEl.textContent="🖥️ Rzeczywisty node"; }'
        '  else if(backing==="virtual-twin"){ backEl.className="dt-backing sim"; backEl.textContent="🧬 Wirtualny digital twin"; }'
        '  else { backEl.className="dt-backing human"; backEl.textContent="👤 Człowiek (real)"; }'
        '  row.append(b, n, backEl);'
        '  /* Kompetencje jako chipsy */'
        '  const comps = (p.competencies||[]).slice(0,5);'
        '  if(comps.length){'
        '    const cc=document.createElement("span");cc.style.fontSize="9px";cc.style.color="var(--dim)";cc.textContent="komp: ";'
        '    comps.forEach(c=>{const ch=document.createElement("span");ch.className="comp-chip";ch.textContent=c;cc.append(ch);});'
        '    row.append(cc);'
        '  }'
        '  /* Inne komponenty (z backendu) */'
        '  if(p.components && p.components.length){'
        '    const ic=document.createElement("span");ic.style.fontSize="8.5px";ic.style.marginLeft="4px";'
        '    ic.innerHTML = "komponenty: <span style=\'color:#a493d6\'>"+p.components.join(" · ")+"</span>";'
        '    row.append(ic);'
        '  }'
        '  const g=document.createElement("span");g.style.fontSize="8.5px";g.style.color="var(--faint)";g.textContent=" grants:"+(p.grants||[]).length;'
        '  row.append(g);'
        '  if(p.model){const m=document.createElement("span");m.className="llmtag";m.textContent=p.model;row.append(m);}'
        '  /* mode (real / sim) — podgląd + przełącznik */'
        '  const hasControl = (p.competencies||[]).some(c=>/kvm|lenovo|signal|node/i.test(c)) || /lenovo|laptop|node/i.test(p.id);'
        '  if(hasControl || p.backing==="real-node" || p.backing==="virtual-twin"){'
        '    const modeSel=document.createElement("select");modeSel.className="dt-mode";'
        '    const oR=document.createElement("option");oR.value="real";oR.text="Rzeczywisty node";'
        '    const oS=document.createElement("option");oS.value="sim";oS.text="Wirtualny (sim)";'
        '    modeSel.append(oR,oS);'
        '    modeSel.value = p.mode || "real";'
        '    modeSel.onchange = async ()=>{ await fetch("/api/work/person/mode",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id:p.id,mode:modeSel.value})}); loadDigitalTwin(); };'
        '    row.append(modeSel);'
        '    const mn=document.createElement("span");mn.style.fontSize="8px";mn.style.color="var(--dim)";'
        '    mn.textContent = p.mode==="sim" ? " (symulacja — bez sprzętu)" : " (fizyczny KVM/hardware)";'
        '    row.append(mn);'
        '  }'
        '  /* toggle + temp disable */'
        '  const tgl=document.createElement("button"); tgl.style.fontSize="9px"; tgl.style.marginLeft="4px";'
        '  tgl.textContent = isEn ? "⏸ wyłącz" : "▶ włącz";'
        '  tgl.onclick = async ()=>{ await fetch("/api/work/person/toggle",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id:p.id, enabled: !isEn})}); loadDigitalTwin(); };'
        '  row.append(tgl);'
        '  const tmp=document.createElement("button"); tmp.style.fontSize="8px"; tmp.textContent="5min";'
        '  tmp.onclick = async ()=>{ const until = Math.floor(Date.now()/1000)+300; await fetch("/api/work/person/toggle",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({id:p.id, enabled:false, disabled_until:until})}); loadDigitalTwin(); };'
        '  row.append(tmp);'
        '  if(p.disabled_until){ const u=document.createElement("span"); u.style.fontSize="8px"; u.style.color="#c66"; u.textContent=" (wyłączony do "+(new Date((typeof p.disabled_until==="number"?p.disabled_until*1000:p.disabled_until)).toLocaleTimeString())+")"; row.append(u); }'
        '  el.append(row);'
        ' });'
        '}catch(e){ document.getElementById("dt-status").textContent="błąd: "+e; }}'
        'loadDigitalTwin();'
        'async function continueKoru(btn){const s=document.getElementById("korubtnstatus");'
        ' btn.disabled=true;s.textContent="uruchamiam koru…";'
        ' try{const r=await fetch("/api/work/koru",{method:"POST",'
        '  headers:{"Content-Type":"application/json"},body:JSON.stringify({lane:"queue"})});'
        '  const d=await r.json();'
        '  s.textContent=d.ok?(d.already_running?"koru już działa":"koru uruchomiony — pętla wznowiona"):("błąd: "+(d.error||"?"));'
        '  loadStatus();'
        ' }catch(e){s.textContent="błąd: "+e;}btn.disabled=false;}'
        # ---- czas względny (obsługuje epoch-sekundy i ISO) + akcje ticketów ----
        'function fmtTime(v){if(!v)return"";let ms;'
        ' if(typeof v==="number")ms=v<1e12?v*1000:v;'
        ' else{const d=Date.parse(v);if(isNaN(d))return"";ms=d;}'
        ' const s=Math.max(0,(Date.now()-ms)/1000);'
        ' if(s<90)return Math.round(s)+"s temu";if(s<5400)return Math.round(s/60)+"m temu";'
        ' if(s<172800)return Math.round(s/3600)+"h temu";return new Date(ms).toLocaleString();}'
        'function mkTkBtn(label,fn,primary){const b=document.createElement("button");'
        ' b.className="tkbtn"+(primary?" primary":"");b.textContent=label;b.onclick=fn;return b;}'
        'async function ticketAct(id,action,note){const s=document.getElementById("dbgstatus");'
        ' if(s)s.textContent=id+": "+(action||"notatka")+"…";'
        ' try{const r=await fetch("/api/work/ticket",{method:"POST",'
        '   headers:{"Content-Type":"application/json"},body:JSON.stringify({id,action,note:note||""})});'
        '  const d=await r.json();'
        '  if(s)s.textContent=d.ok?(id+" · "+(action||"notatka")+" ✓ ("+new Date().toLocaleTimeString()+")")'
        '    :(id+" błąd: "+(d.error||"?"));'
        '  loadQueue();loadStatus();loadUnblocks();'
        ' }catch(e){if(s)s.textContent=id+" błąd: "+e;}}'
        'async function archiveAllDone(){const s=document.getElementById("dbgstatus"); if(s)s.textContent="Archiwizuję zakończone...";'
        ' try{'
        '  const r=await fetch("/api/work/queue?include_done=true"); const d=await r.json();'
        '  const dones = (d.tickets||[]).filter(t => t.status==="done");'
        '  for(const t of dones){'
        '    await fetch("/api/work/ticket",{method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({id:t.id, action:"archive"})});'
        '  }'
        '  if(s)s.textContent="Zarchiwizowano "+dones.length+" ticketów."; loadQueue();'
        ' }catch(e){if(s)s.textContent="Błąd archiwizacji: "+e;}}'
        'function ticketNoteInline(id,act){act.innerHTML="";'
        ' const i=document.createElement("input");i.className="tk-note";i.placeholder="notatka…";'
        ' const ok=mkTkBtn("Zapisz",()=>{if(i.value.trim())ticketAct(id,"note",i.value.trim());});'
        ' i.addEventListener("keydown",e=>{if(e.key==="Enter"&&i.value.trim())ticketAct(id,"note",i.value.trim());});'
        ' act.append(i,ok);i.focus();}'
        # ---- render pojedynczego ticketu: LLM tagi + node + druga linia procesów ----
        'function renderTicket(t){const wrap=document.createElement("div");wrap.className="tk-wrap";'
        ' const row=document.createElement("div");row.className="tk";'
        ' row.onclick = (e) => { if (e.target.tagName !== "BUTTON" && !e.target.closest("button")) showTicketHistory(t.id); };'
        ' const id=document.createElement("span");id.className="tid";id.textContent=t.id||"";'
        ' const stt=document.createElement("span");'
        '  const auto = t.autonomy || "";'
        '  let stClass = "tst-"+(t.status||"open");'
        '  let stText = (t.status||"").replace("_"," ");'
        '  if (auto === "granted_blocked") { stClass = "tst-blocked tst-granted"; stText = "blocked (granted)"; }'
        '  else if (auto === "granted_open" || auto === "granted") { stClass = "tst-open tst-granted"; }'
        '  stt.className = "tst " + stClass;'
        '  stt.textContent = stText;'
        ' const main=document.createElement("div");main.className="tk-main";'
        '  const nm=document.createElement("span");nm.className="tk-name tkbtn";nm.textContent=t.name||"";'
        '  nm.style.color="#0066cc";nm.style.cursor="pointer";nm.style.textDecoration="underline";nm.style.fontWeight="500";'
        '  nm.style.padding="2px 6px";nm.style.border="1px solid #aaa";nm.style.background="#f5f5f5";nm.style.borderRadius="3px";'
        '  nm.title="Kliknij nazwę aby otworzyć popup z pełną historią: dialogi LLM (prompty + odpowiedzi + base64 zdjęcia z capture/quad), zdarzenia i timeline";'
        '  nm.onclick = (e) => { e.stopImmediatePropagation(); showTicketHistory(t.id); };'
        '  nm.onmouseover = () => { nm.style.background="#e8e8e8"; };'
        '  nm.onmouseout = () => { nm.style.background="#f5f5f5"; };'
        '  main.append(nm);'
        '  (t.llm||[]).forEach(x=>{const l=document.createElement("span");l.className="llmtag";l.textContent=x;main.append(l);});'
        '  if(t.llm_model){const lm=document.createElement("span");lm.className="llmtag";lm.textContent="🤖 "+t.llm_model;main.append(lm);}'
        '  if(t.node){const nd=document.createElement("span");nd.className="nodechip";nd.textContent=t.node;main.append(nd);}'
        '  if(t.owner){const ow=document.createElement("span");ow.className="nodechip";ow.style.background="rgba(75,179,166,.2)";ow.textContent=(t.owner.type==="human"?"👤 ":"🤖 ")+(t.owner.name||t.owner.id);main.append(ow);}'
        '  if(t.assigned_person && !t.owner){const ap=document.createElement("span");ap.className="nodechip";ap.textContent="👤 "+t.assigned_person;main.append(ap);}'
        '  if(t.schedule){const sc=document.createElement("span");sc.className="schedchip";sc.textContent=t.schedule;main.append(sc);}'
        '  /* server now provides t.grant + t.autonomy (added for long-term viz of autonomous work) */'
        '  let gh = (t.grant && (t.grant.key || t.grant)) || ticketGrantHit(t);'
        '  if(gh){const gc=document.createElement("span");gc.className="grantchip";'
        '   gc.textContent="✓ grant: "+gh;gc.title="Trwałe odblokowanie (per typ lub ticket) — autonomia nie będzie ponownie prosić człowieka o ten sam przypadek";main.append(gc);}'
        '  if (t.autonomy && t.autonomy.includes("granted")) {'
        '    const ap=document.createElement("span");ap.className="grantchip"; ap.style.background="var(--done-bg)";ap.style.color="var(--done)";'
        '    ap.textContent = "auto"; ap.title = t.autonomy + (t.autonomy_note?": "+t.autonomy_note:""); main.append(ap); }'
        ' const meta=document.createElement("span");meta.className="tsrc";'
        '  const wh=document.createElement("span");wh.className="tk-when";wh.textContent=t.updated?("zmiana "+fmtTime(t.updated)):"";'
        '  meta.append(wh,document.createTextNode(t.source?(" · "+t.source):""));'
        ' const act=document.createElement("span");act.className="tk-act";'
        '  const bl=(t.status==="blocked"||t.status==="waiting_input");'
        '  const wip=(t.status==="in_progress"||t.status==="claimed");'
        '  if(bl){const gl = (t.grant && (t.grant.key || t.grant)) || ticketGrantHit(t);'
        '   const btnLabel = gl ? "Otwórz (force — grant)" : "Odblokuj ▶ (+typ)";'
        '   act.append(mkTkBtn(btnLabel,()=>ticketAct(t.id,"unblock"),!gl));'
        '   if(gl) act.append(mkTkBtn("Granty",scrollToGrants)); }'
        '  if(t.status==="open")act.append(mkTkBtn("▶ Start",()=>ticketAct(t.id,"start"),true));'
        '  if(wip){act.append(mkTkBtn("Gotowe",()=>ticketAct(t.id,"done")));'
        '   act.append(mkTkBtn("Wstrzymaj",()=>ticketAct(t.id,"block")));}'
        '  if(bl||wip||t.status==="open")act.append(mkTkBtn("Notatka",()=>ticketNoteInline(t.id,act)));'
        '  if(t.editable)act.append(mkTkBtn("Edytuj",()=>openTkModal(t,true)));'
        '  if(t.status!=="done"&&t.status!=="closed"&&t.status!=="cancelled")'
        '   act.append(mkTkBtn("Zamknij",()=>ticketAct(t.id,"close")));'
        '  if(t.status==="done") {'
        '   const isArch = (t.sprint || "") === "archive";'
        '   const lbl = isArch ? "Przywróć" : "Archiwizuj";'
        '   const actName = isArch ? "unarchive" : "archive";'
        '   act.append(mkTkBtn(lbl,()=> { if(confirm(lbl + " ticket "+t.id+"?")) ticketAct(t.id, actName); } ));'
        ' }'
        '  act.append(mkTkBtn("Usuń",()=>{ticketAct(t.id,"delete");}));'
        ' row.append(id,stt,main,meta,act);wrap.append(row);'
        ' if(t.procs&&t.procs.length){const sub=document.createElement("div");sub.className="tk-sub";'
        '  const names=t.procs.slice(0,3).map(p=>p.label||p.kind||p.detail||"proces");'
        '  const b=document.createElement("b");b.textContent="procesy: ";sub.append(b,document.createTextNode('
        '   names.join("  │  ")+(t.procs_total>3?"  …  ("+t.procs_total+")":"")));'
        '  sub.title="Kliknij: pełna lista procesów";sub.onclick=()=>openTkModal(t,t.editable);wrap.append(sub);}'
        ' const hist=document.createElement("span");hist.style.fontSize="9px";hist.style.marginLeft="6px";hist.style.color="var(--accent)";hist.style.cursor="pointer";hist.textContent="📜 Historia";'
        ' hist.onclick=(e)=>{e.stopImmediatePropagation(); showTicketHistory(t.id);};'
        ' wrap.append(hist);'
        ' /* also make name clickable for history */'
        ' nm.style.cursor="pointer"; nm.title="Kliknij aby zobaczyć historię LLM i zdarzeń";'
        ' nm.onclick=(e)=>{e.stopImmediatePropagation(); showTicketHistory(t.id);};'
        ' return wrap;}'
        # ---- historia ticketa: zdarzenia + dialogi LLM + base64 zdjęcia ----
        'async function showTicketHistory(tid){'
        '  let modal = document.getElementById("tkmodal");'
        '  let body = document.getElementById("tkmodal-body");'
        '  if(modal)modal.classList.add("open");'
        '  if(!modal || !body){'
        '    modal = document.createElement("div");'
        '    modal.id = "tkmodal";'
        '    modal.style.position = "fixed";'
        '    modal.style.top = "0";'
        '    modal.style.left = "0";'
        '    modal.style.width = "100%";'
        '    modal.style.height = "100%";'
        '    modal.style.background = "rgba(0,0,0,0.6)";'
        '    modal.style.display = "flex";'
        '    modal.style.alignItems = "center";'
        '    modal.style.justifyContent = "center";'
        '    modal.style.zIndex = "9999";'
        '    modal.onclick = function(e){ if (e.target === modal) modal.remove(); };'
        '    body = document.createElement("div");'
        '    body.id = "tkmodal-body";'
        '    body.className = "modal-card";'
        '    body.style.width = "min(820px, 95vw)";'
        '    body.style.maxHeight = "85vh";'
        '    body.style.overflow = "auto";'
        '    modal.appendChild(body);'
        '    document.body.appendChild(modal);'
        '  }'
        '  body.innerHTML = "<div class=\\"hist-head\\"><h3>Historia ticketa " + tid + "</h3><button class=\\"hist-close\\" onclick=\\"closeTkModal()\\" title=\\"Zamknij\\">✕</button></div><div>Ładowanie…</div>";'
        '  try {'
        '    const [llmRes, evRes] = await Promise.all(['
        '      fetch("/api/ticket/llm-history?ticket=" + encodeURIComponent(tid)).then(r => r.json().catch(() => ({}))),'
        '      fetch("/api/ticket/events?ticket=" + encodeURIComponent(tid)).then(r => r.json().catch(() => ({})))'
        '    ]);'
        '    let h = "<div class=\\"hist-tabs\\">";'
        '    h += "<button class=\\"hist-tab\\" onclick=\\"showLlmTab(this, \'" + tid + "\')\\">🤖 LLM Dialogi</button>";'
        '    h += "<button class=\\"hist-tab\\" onclick=\\"showEventsTab(this, \'" + tid + "\')\\">📋 Zdarzenia</button>";'
        '    h += "<button class=\\"hist-tab\\" onclick=\\"showImagesTab(this, \'" + tid + "\')\\">🖼️ Zdjęcia</button>";'
        '    h += "</div><div id=\\"hist-content\\"></div>";'
        '    body.innerHTML = body.innerHTML.replace("Ładowanie…", h);'
        '    const content = body.querySelector("#hist-content");'
        '    window._histData = {llm: llmRes, ev: evRes, tid: tid};'
        '    showLlmTab(body.querySelector(".hist-tab"), tid);'
        '  } catch(e) {'
        '    body.innerHTML = "<h3>Historia " + tid + "</h3><pre>Błąd: " + escapeHtml(e + "") + "\\n\\nSprawdź journal: ~/.urirun/host-dashboard/journal/" + tid + "-llm.jsonl</pre>";'
        '  }'
        '}'
        'function showLlmTab(btn, tid) {'
        '  const c = document.getElementById("hist-content"); if(!c) return;'
        '  const d = window._histData || {};'
        '  let html = "<h4>🤖 Historia dialogów LLM (kolejność chronologiczna)</h4>";'
        '  const traces = (d.llm && d.llm.traces) || [];'
        '  if (traces.length === 0) {'
        '    html += "<div class=\\"hist-empty\\">Brak śladów. Uruchom prepare_and_validate lub deliver z ticket=" + tid + " aby wygenerować pełne logi (z obrazami dla TEACHER).</div>";'
        '  } else {'
        '    traces.forEach((e, i) => {'
        '      const phase = (e.phase || e.event || "llm").toUpperCase();'
        '      const model = e.model || "";'
        '      const isUser = phase.includes("EXECUTOR") || phase.includes("MAIN");'
        '      const when = e.ts ? fmtTime(e.ts) : "";'
        '      const whenFull = e.ts ? new Date((e.ts<1e12?e.ts*1000:e.ts)).toLocaleString() : "";'
        '      html += "<div class=\\"hist-trace" + (isUser ? " user" : "") + "\\">";'
        '      html += "<div class=\\"hist-trace-hdr\\">" + phase + (model ? " <span class=llmtag>" + model + "</span>" : "") + (when ? " <span class=when title=\\"" + whenFull + "\\">· " + when + "</span>" : "") + "</div>";'
        '      if (e.prompt) {'
        '        html += "<div class=\\"hist-block\\"><small><b>Prompt:</b> <span class=hist-hint>(kliknij, by rozwinąć/zwinąć)</span></small><pre class=hist-pre onclick=\\"this.style.maxHeight=(this.style.maxHeight===\'none\'?\'80px\':\'none\')\\" title=\\"kliknij aby rozwinąć/zwinąć\\">" + escapeHtml(e.prompt) + "</pre></div>";'
        '      }'
        '      if (e.response) {'
        '        html += "<div class=\\"hist-block\\"><small><b>Odpowiedź / decyzja:</b> <span class=hist-hint>(kliknij, by rozwinąć/zwinąć)</span></small><pre class=\\"hist-pre resp\\" onclick=\\"this.style.maxHeight=(this.style.maxHeight===\'none\'?\'120px\':\'none\')\\" title=\\"kliknij aby rozwinąć/zwinąć\\">" + escapeHtml(e.response) + "</pre></div>";'
        '      }'
        '      if (e.image_previews && e.image_previews.length) {'
        '        html += "<div class=\\"hist-block\\" style=\\"border-top:1px solid var(--line)\\"><small><b>📷 Zdjęcia (base64 z capture):</b></small><div class=hist-imgs>";'
        '        e.image_previews.forEach((p, j) => {'
        '          html += "<div><img src=\\"" + p.data_url + "\\" title=\\"" + (p.path || "capture" + j) + "\\" /><div class=hist-img-cap>" + ((p.path||"").split("/").pop() || "img") + "</div></div>";'
        '        });'
        '        html += "</div></div>";'
        '      }'
        '      html += "</div>";'
        '    });'
        '  }'
        '  c.innerHTML = html;'
        '  highlightTab(btn);'
        '}'
        'function showEventsTab(btn, tid) {'
        '  const c = document.getElementById("hist-content"); if(!c) return;'
        '  const d = window._histData || {};'
        '  const evs = (d.ev && (d.ev.events || d.ev.execution || d.ev.timeline)) || [];'
        '  let html = "<h4>Historia zdarzeń i execution</h4>";'
        '  if (evs.length === 0) html += "<div class=\\"hist-empty\\">Brak zdarzeń w journalu.</div>";'
        '  else html += "<pre class=hist-events-pre>" + escapeHtml(JSON.stringify(evs, null, 2)) + "</pre>";'
        '  c.innerHTML = html;'
        '  highlightTab(btn);'
        '}'
        'function showImagesTab(btn, tid) {'
        '  const c = document.getElementById("hist-content"); if(!c) return;'
        '  const d = window._histData || {};'
        '  const traces = (d.llm && d.llm.traces) || [];'
        '  let imgs = [];'
        '  traces.forEach(e => { if (e.image_previews) imgs = imgs.concat(e.image_previews); });'
        '  let html = "<h4>Zdjęcia z capture (base64)</h4>";'
        '  if (imgs.length === 0) html += "<div class=\\"hist-empty\\">Brak zdjęć w śladach dla tego ticketa.</div>";'
        '  else {'
        '    html += "<div class=hist-imgs-lg>";'
        '    imgs.forEach(p => { html += "<div><img src=\\"" + p.data_url + "\\"/><div class=hist-img-cap>" + (p.path||"").split("/").pop() + "</div></div>"; });'
        '    html += "</div>";'
        '  }'
        '  c.innerHTML = html;'
        '  highlightTab(btn);'
        '}'
        'function highlightTab(activeBtn) {'
        '  const parent = activeBtn.parentNode;'
        '  if (!parent) return;'
        '  Array.from(parent.children).forEach(b => b.classList.toggle("active", b===activeBtn));'
        '}'
        'function escapeHtml(s){ if(!s) return ""; return String(s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;"); }'
        # ---- popup ticketu: pełne procesy + edycja (LLM/tekst/node/allow-deny) ----
        'function closeTkModal(){document.getElementById("tkmodal").classList.remove("open");}'
        'async function openTkModal(t,editable){const body=document.getElementById("tkmodal-body");'
        ' body.textContent="";const h=document.createElement("h3");h.textContent=(t.id||"")+" — ładuję…";body.append(h);'
        ' document.getElementById("tkmodal").classList.add("open");'
        ' try{const d=await(await fetch("/api/work/ticket/detail?id="+encodeURIComponent(t.id))).json();'
        '  renderTkModal(t,d,editable);}catch(e){h.textContent=(t.id||"")+" — błąd: "+e;}}'
        'function _pf(label,key,val,ta){const w=document.createElement("div");'
        ' const l=document.createElement("label");l.textContent=label;'
        ' const i=document.createElement(ta?"textarea":"input");i.value=val||"";i.dataset.k=key;if(ta)i.rows=2;'
        ' w.append(l,i);return w;}'
        'function renderTkModal(t,d,editable){const body=document.getElementById("tkmodal-body");body.textContent="";'
        ' const h=document.createElement("h3");h.textContent=(t.id||"")+" — procesy ("+(d.process_total||0)+")";body.append(h);'
        ' const pl=document.createElement("div");pl.className="proc-list";'
        ' (d.processes||[]).forEach(p=>{const r=document.createElement("div");r.className="proc-row";'
        '  const a=document.createElement("span");a.className="pt";a.textContent=p.time||"";'
        '  const b=document.createElement("span");b.className="pl";b.textContent=p.label||p.kind||"";'
        '  const c=document.createElement("span");c.className="pd";c.textContent=p.detail||"";'
        '  r.append(a,b,c);pl.append(r);});'
        ' if(!(d.processes||[]).length){const e=document.createElement("div");e.className="proc-row";'
        '  e.textContent="(brak zarejestrowanych procesów dla tego ticketu)";pl.append(e);}'
        ' body.append(pl);'
        ' if(!editable){const n=document.createElement("div");n.className="edit-hint";'
        '  n.textContent="Ticket zakończony — edycja niedostępna.";body.append(n);return;}'
        ' const hint=document.createElement("div");hint.className="edit-hint";'
        '  hint.textContent="Edycja (puste pole = bez zmian):";body.append(hint);'
        ' const g=document.createElement("div");g.className="edit-grid";'
        '  g.append(_pf("Nazwa ticketu","name",t.name),_pf("Opis (zastąpi istniejący)","description","",true),'
        '   _pf("LLM (tagi, po przecinku)","llm",(d.llm&&d.llm.length?d.llm:t.llm||[]).join(", ")),'
        '   _pf("LLM Model","llm_model",d.llm_model||t.llm_model||""),'
        '   _pf("Node / maszyna","node",d.node||t.node||""),'
        '   _pf("Owner (digital person id lub human)","owner", (t.owner&&t.owner.id)||t.assigned_person||""),'
        '   _pf("Assigned Person","assigned_person",t.assigned_person||""),'
        '   _pf("Harmonogram (np. codziennie 08:00 / cron)","schedule",d.schedule||t.schedule||""),'
        '   _pf("Allow URI (po przecinku)","allow",(d.allow||[]).join(", "),true),'
        '   _pf("Deny URI (po przecinku)","deny",(d.deny||[]).join(", "),true));'
        ' body.append(g);'
        ' const btn=document.createElement("button");btn.className="edit-save";btn.textContent="Zapisz zmiany";'
        ' const st=document.createElement("span");st.className="modal-status";'
        ' btn.onclick=async()=>{const payload={id:t.id};'
        '  g.querySelectorAll("[data-k]").forEach(i=>{const v=i.value.trim();'
        '   if(["llm","allow","deny","node","schedule"].includes(i.dataset.k)||v)payload[i.dataset.k]=v;});'
        '  st.textContent="zapisuję…";btn.disabled=true;'
        '  try{const r=await(await fetch("/api/work/ticket/edit",{method:"POST",'
        '    headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)})).json();'
        '   st.textContent=r.ok?("zapisano ✓ ("+new Date().toLocaleTimeString()+")"):("błąd: "+(r.error||"?"));'
        '   if(r.ok)loadQueue();}catch(e){st.textContent="błąd: "+e;}btn.disabled=false;};'
        ' const bar=document.createElement("div");bar.append(btn,st);body.append(bar);}'
        'async function loadQueue(){try{'
        ' const showArchived = document.getElementById("showArchived") ? document.getElementById("showArchived").checked : false;'
        ' const url = showArchived ? "/api/work/queue?include_done=true&sprint=archive" : "/api/work/queue";'
        ' const r=await fetch(url);const d=await r.json();'
        ' const sec=document.getElementById("queue");sec.hidden=false;'
        ' const k=d.koru||{};'
        ' const st=document.getElementById("korustate");'
        ' st.className=k.running?"koru-live":"koru-dead";'
        ' st.textContent=k.running?"● RUNNING (loop nie stoi)":"○ stopped";'
        ' document.getElementById("qcount").textContent=d.total||0;'
        ' const granted = (d.tickets||[]).filter(t => (t.autonomy||"").includes("granted")).length;'
        ' const grantedEl = document.getElementById("qgranted");'
        ' if (grantedEl) grantedEl.textContent = granted ? " · " + granted + " granted (autonomous)" : "";'
        ' document.getElementById("korulast").textContent=k.last_activity||"";'
        ' const list=document.getElementById("ticketlist");'
        ' list.replaceChildren(...(d.tickets||[]).map(t=>renderTicket(t)));'
        ' loadDigitalTwin();'
        ' clearTimeout(loadQueue._t);loadQueue._t=setTimeout(loadQueue,5000);'
        '}catch(e){clearTimeout(loadQueue._t);loadQueue._t=setTimeout(loadQueue,10000);}}'
        'loadQueue();'
        'async function loadActive(){try{'
        ' const r=await fetch("/api/work/active");const d=await r.json();'
        ' const actives=d.active||[];'
        ' document.getElementById("activecount").textContent=actives.length;'
        ' const sec=document.getElementById("active");'
        ' sec.hidden=actives.length===0;'
        ' const list=document.getElementById("activelist");list.textContent="";'
        ' actives.forEach(a=>{'
        '  const row=document.createElement("div");row.className="tk";'
        '  const b=document.createElement("span");b.className="tst";'
        '  b.textContent=a.badge||"▶";'
        '  if(a.badge_label==="pause")b.style.background="#fde047";'
        '  else if(a.badge_label==="stop")b.style.background="#fda4af";'
        '  else b.style.background="var(--run-bg)";'
        '  const id=document.createElement("span");id.className="tid";id.textContent=a.id;'
        '  const nm=document.createElement("span");nm.textContent=a.name||"";'
        '  const wk=document.createElement("span");wk.className="tsrc";wk.textContent=" · "+(a.worker||"");'
        '  row.append(b,id,nm,wk);'
        '  if(a.expires_in!=null){const ex=document.createElement("span");ex.className="tk-when";ex.textContent=" "+a.expires_in+"s";row.append(ex);}'
        '  list.append(row);'
        ' });'
        ' clearTimeout(loadActive._t);loadActive._t=setTimeout(loadActive,3000);'
        '}catch(e){clearTimeout(loadActive._t);loadActive._t=setTimeout(loadActive,8000);}}'
        'loadActive();'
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
        # ---- Kopiowanie do JSON: pojedyncza sekcja i cały panel ----
        'async function copyEndpoint(url,key,btn){const old=btn.textContent;btn.disabled=true;btn.textContent="…";'
        ' try{const d=await(await fetch(url)).json();const obj=(key&&d[key]!==undefined)?d[key]:d;'
        '  const ok=await copyToClipboard(JSON.stringify(obj,null,1));btn.textContent=ok?"✓ JSON":"ręcznie";'
        ' }catch(e){btn.textContent="błąd";}'
        ' setTimeout(()=>{btn.textContent=old;btn.disabled=false;},1900);}'
        'async function copyPanel(btn){const old=btn.textContent;btn.disabled=true;btn.textContent="pobieram…";'
        ' try{const[st,q,ops,runs,ulog]=await Promise.all(['
        '   fetch("/api/work/status").then(r=>r.json()),'
        '   fetch("/api/work/queue").then(r=>r.json()),'
        '   fetch("/api/work/ops").then(r=>r.json()),'
        '   fetch("/api/work/runs").then(r=>r.json()),'
        '   fetch("/api/work/uri-log").then(r=>r.json())]);'
        '  const panel={continuity:st,queue:q,ops:ops.ops,runs:runs.runs,uriLog:ulog.events};'
        '  const text=JSON.stringify(panel,null,1);const ok=await copyToClipboard(text);'
        '  btn.textContent=ok?("✓ panel w schowku ("+Math.round(text.length/1024)+" kB)"):"skopiuj ręcznie";'
        ' }catch(e){btn.textContent="błąd: "+e;}'
        ' setTimeout(()=>{btn.textContent=old;btn.disabled=false;},2600);}'
        # ---- Operacje do zatwierdzenia (confirm queue) ----
        'function opRow(o){const row=document.createElement("div");row.className="op";'
        ' const main=document.createElement("div");'
        ' const t=document.createElement("div");t.className="otitle";t.textContent=o.title||o.uri||o.id;main.append(t);'
        ' if(o.uri){const u=document.createElement("div");u.className="ouri";u.textContent=o.uri;main.append(u);}'
        ' if(o.desc){const d=document.createElement("div");d.className="odesc";d.textContent=o.desc;main.append(d);}'
        ' if(o.cmd){const c=document.createElement("div");c.className="ocmd";c.textContent="$ "+o.cmd;main.append(c);}'
        ' if(o.llm){const lm=document.createElement("div");lm.className="op-llm";lm.textContent=o.llm;main.append(lm);}'
        ' const side=document.createElement("div");side.className="op-btns";'
        ' if(o.status==="pending"){'
        '  const ok=document.createElement("button");ok.className="op-confirm";ok.textContent="Zatwierdź ▶";'
        '  ok.onclick=()=>opAction(o.id,"confirm",row);'
        '  const no=document.createElement("button");no.className="op-reject";no.textContent="Odrzuć";'
        '  no.onclick=()=>opAction(o.id,"reject",row);side.append(ok,no);'
        ' }else{const st=document.createElement("span");st.className="op-st ost-"+o.status;'
        '  st.textContent=o.status;side.append(st);}'
        ' const tm=document.createElement("div");tm.className="op-time";'
        '  tm.textContent=(o.status==="pending"?"dodano ":"zmiana ")+fmtTime(o.updated||o.created);'
        '  side.append(tm);'
        ' row.append(main,side);return row;}'
        'async function opAction(id,action,row){row.querySelectorAll("button").forEach(b=>b.disabled=true);'
        ' try{await fetch("/api/work/ops/"+action,{method:"POST",'
        '  headers:{"Content-Type":"application/json"},body:JSON.stringify({id})});'
        '  loadOps();if(action==="confirm")loadRuns();'
        ' }catch(e){row.querySelectorAll("button").forEach(b=>b.disabled=false);}}'
        'async function loadOps(){try{'
        ' const r=await fetch("/api/work/ops");const d=await r.json();const ops=d.ops||[];'
        ' const sec=document.getElementById("ops");sec.hidden=ops.length===0;'
        ' document.getElementById("opcount").textContent=ops.filter(o=>o.status==="pending").length;'
        ' document.getElementById("oplist").replaceChildren(...ops.map(opRow));'
        ' clearTimeout(loadOps._t);loadOps._t=setTimeout(loadOps,4000);'
        '}catch(e){clearTimeout(loadOps._t);loadOps._t=setTimeout(loadOps,10000);}}'
        'loadOps();'
        # ---- Logi URI (what urirun is running) ----
        'function ustClass(s){if(s==="degraded")return"ust-degraded";'
        ' if(s==="fail"||s==="failed"||s==="error")return"ust-fail";'
        ' if(s==="ok"||s==="known-good"||s==="done")return"ust-ok";return"";}'
        'async function loadUriLog(){try{'
        ' const r=await fetch("/api/work/uri-log");const d=await r.json();const ev=d.events||[];'
        ' const sec=document.getElementById("urilog");sec.hidden=ev.length===0;'
        ' document.getElementById("ulogcount").textContent=ev.length;'
        ' document.getElementById("uloglist").replaceChildren(...ev.map(e=>{'
        '  const row=document.createElement("div");row.className="ue";'
        '  const dot=document.createElement("span");dot.className="ust "+ustClass(e.status);'
        '  const cat=document.createElement("span");cat.className="ucat";cat.textContent=e.category||"";'
        '  const box=document.createElement("div");'
        '  const u=document.createElement("div");u.className="uuri";u.textContent=e.uri||"";box.append(u);'
        '  if(e.narration){const n=document.createElement("div");n.className="unar";n.textContent=e.narration;box.append(n);}'
        '  row.append(dot,cat,box);return row;}));'
        ' clearTimeout(loadUriLog._t);loadUriLog._t=setTimeout(loadUriLog,3500);'
        '}catch(e){clearTimeout(loadUriLog._t);loadUriLog._t=setTimeout(loadUriLog,10000);}}'
        'loadUriLog();'
        # ---- Konsola shell ----
        'const shout=document.getElementById("shout");'
        'document.getElementById("shform").addEventListener("submit",async function(ev){'
        ' ev.preventDefault();const inp=document.getElementById("shcmd");const cmd=inp.value.trim();'
        ' if(!cmd)return;shout.textContent+="["+new Date().toLocaleTimeString()+"] $ "+cmd+"\\n";'
        ' inp.value="";shout.scrollTop=shout.scrollHeight;'
        ' try{const r=await fetch("/api/work/shell",{method:"POST",'
        '  headers:{"Content-Type":"application/json"},body:JSON.stringify({cmd})});const d=await r.json();'
        '  if(d.ok){shout.textContent+=(d.out||"");'
        '   if(d.out&&!d.out.endsWith("\\n"))shout.textContent+="\\n";'
        '   shout.textContent+="[exit "+d.exit+(d.truncated?" · output obcięty":"")+"]\\n\\n";}'
        '  else{shout.textContent+="[błąd] "+(d.error||"?")+"\\n\\n";}'
        ' }catch(e){shout.textContent+="[błąd] "+e+"\\n\\n";}'
        ' shout.scrollTop=shout.scrollHeight;});'
        # ---- Watchdog: zapętlenia + rootcause + przerwij pętlę ----
        'async function loadWatchdog(){try{'
        ' const d=await(await fetch("/api/work/watchdog")).json();'
        ' const box=document.getElementById("watchdog");const stuck=(d&&d.stuck)||[];'
        ' box.classList.toggle("on",stuck.length>0);'
        ' const list=document.getElementById("wd-list");list.textContent="";'
        ' stuck.forEach(t=>{const row=document.createElement("div");row.className="wd-item";'
        '  const id=document.createElement("span");id.className="wd-id";id.textContent=t.id;'
        '  const mid=document.createElement("div");'
        '   const cat=document.createElement("span");cat.className="wd-cat";cat.textContent=t.category;'
        '   const rc=document.createElement("div");rc.className="wd-rc";'
        '    rc.textContent=t.rootcause+" → "+t.action+(t.streak?("  (streak "+t.streak+", drive_failed "+t.drive_failed+")"):"")'
        '     +(t.dead_loop?("  ⛔ OSCYLACJA "+t.cycles+"× — Odblokuj NIE pomoże, usuń rootcause"):"");'
        '   mid.append(cat,rc);'
        '  const acts=document.createElement("div");acts.style.cssText="display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end";'
        '  if(t.dead_loop){const cb=document.createElement("button");cb.className="wd-fix";'
        '   cb.textContent="⛔ Zdiagnozuj ("+t.cycles+"× cykl)";cb.onclick=()=>wdBreak(t.id,cb);acts.append(cb);}'
        '  else{const b=document.createElement("button");b.className="wd-fix";b.textContent="Przerwij pętlę ▸";'
        '   b.onclick=()=>wdUnstick(t.id,b);acts.append(b);}'
        '  if(t.category==="no_executor"||t.category==="idle_claim"||t.dead_loop){'
        '   const ra=document.createElement("button");ra.className="wd-fix";ra.style.background="#2f8f84";'
        '   ra.textContent="▶ Wykonaj agentem";ra.onclick=()=>wdRunAgent(t.id,ra);acts.append(ra);}'
        '  row.append(id,mid,acts);list.append(row);});'
        ' clearTimeout(loadWatchdog._t);loadWatchdog._t=setTimeout(loadWatchdog,8000);'
        '}catch(e){clearTimeout(loadWatchdog._t);loadWatchdog._t=setTimeout(loadWatchdog,15000);}}'
        'loadWatchdog();'
        'async function wdUnstick(id,btn){const st=document.getElementById("wd-status");'
        ' btn.disabled=true;st.textContent=id+": przerywam pętlę…";'
        ' try{const r=await(await fetch("/api/work/watchdog",{method:"POST",'
        '   headers:{"Content-Type":"application/json"},body:JSON.stringify({action:"unstick",id})})).json();'
        '  if(r.ok){st.textContent=id+" → blocked, eskalowano do operatora ✓ ("+new Date().toLocaleTimeString()+")";'
        '   loadWatchdog();loadQueue();}else{st.textContent="błąd: "+(r.error||"?");btn.disabled=false;}'
        ' }catch(e){st.textContent="błąd: "+e;btn.disabled=false;}}'
        'async function wdBreak(id,btn){const st=document.getElementById("wd-status");btn.disabled=true;'
        ' st.textContent=id+": diagnozuję oscylację…";'
        ' try{const r=await(await fetch("/api/work/watchdog",{method:"POST",'
        '   headers:{"Content-Type":"application/json"},body:JSON.stringify({action:"circuit-break",id})})).json();'
        '  st.textContent=r.ok?(id+" → breaker otwarty, diagnoza "+(r.diagnosis||"?")+" ✓ — NIE odblokowuj bez fixu"):("błąd: "+(r.error||"?"));'
        '  loadWatchdog();loadQueue();}catch(e){st.textContent="błąd: "+e;btn.disabled=false;}}'
        'async function wdRunAgent(id,btn){const st=document.getElementById("wd-status");btn.disabled=true;'
        ' st.textContent=id+": uruchamiam agenta (claude -p)…";'
        ' try{const r=await(await fetch("/api/work/agents",{method:"POST",'
        '   headers:{"Content-Type":"application/json"},body:JSON.stringify({action:"run-ticket",id})})).json();'
        '  st.textContent=r.ok?(id+" → agent "+(r.agent||"")+" wykonuje realnie (patrz Runs) ✓"):("błąd: "+(r.error||"?"));'
        '  loadRuns();}catch(e){st.textContent="błąd: "+e;btn.disabled=false;}}'
        # ---- Luki (gap://): czego brakuje do autonomii, per-ticket + systemowo ----
        'async function loadGaps(){try{'
        ' const d=await(await fetch("/api/work/gaps")).json();'
        ' const box=document.getElementById("gaps");const rows=(d&&d.tickets)||[];'
        ' box.classList.toggle("on",rows.length>0||((d.systemic||[]).length>0));'
        ' const sys=document.getElementById("gaps-sys");sys.textContent="";'
        ' (d.systemic||[]).forEach(s=>{const p=document.createElement("div");p.className="gap-sys";'
        '  const b=document.createElement("b");b.textContent="• ";p.append(b,document.createTextNode(s));sys.append(p);});'
        ' const list=document.getElementById("gaps-list");list.textContent="";'
        ' rows.forEach(r=>{const row=document.createElement("div");row.className="gap-item";'
        '  const id=document.createElement("span");id.className="gap-id";id.textContent=r.id;'
        '  const rdy=document.createElement("span");rdy.className="gap-rdy "+(r.ready?"yes":"no");'
        '   rdy.textContent=r.ready?"gotowy":"luka";'
        '  const nx=document.createElement("span");nx.className="gap-next";'
        '   nx.textContent=r.next_action+((r.missing&&r.missing.length)?("  ["+r.missing.join(", ")+"]"):"");'
        '  row.append(id,rdy,nx);list.append(row);});'
        ' clearTimeout(loadGaps._t);loadGaps._t=setTimeout(loadGaps,12000);'
        '}catch(e){clearTimeout(loadGaps._t);loadGaps._t=setTimeout(loadGaps,20000);}}'
        'loadGaps();'
        # ---- Pętla korekcyjna (loop://): plan + uruchom cykl autonomicznie ----
        'async function loadLoop(){try{'
        ' const d=await(await fetch("/api/work/loop")).json();'
        ' const box=document.getElementById("loop");const acts=(d&&d.actions)||[];'
        ' box.classList.toggle("on",acts.length>0);'
        ' const list=document.getElementById("loop-list");list.textContent="";'
        ' acts.forEach(a=>{const row=document.createElement("div");row.className="loop-item";'
        '  const id=document.createElement("span");id.className="gap-id";id.textContent=a.ticket;'
        '  const act=document.createElement("span");act.className="loop-act "+a.risk;act.textContent=a.action;'
        '  const why=document.createElement("span");why.className="loop-why";why.textContent=a.reason;'
        '  row.append(id,act,why);list.append(row);});'
        ' clearTimeout(loadLoop._t);loadLoop._t=setTimeout(loadLoop,12000);'
        '}catch(e){clearTimeout(loadLoop._t);loadLoop._t=setTimeout(loadLoop,20000);}}'
        'loadLoop();'
        'async function runLoopCycle(btn){const st=document.getElementById("loop-st");btn.disabled=true;'
        ' const auto=document.getElementById("loop-auto").checked;'
        ' st.textContent="uruchamiam cykl"+(auto?" (auto-agent — zmienia repo)":" (safe)")+"…";'
        ' try{const r=await(await fetch("/api/work/loop",{method:"POST",'
        '   headers:{"Content-Type":"application/json"},body:JSON.stringify({apply:true,auto_agent:auto})})).json();'
        '  st.textContent=r.ok?("cykl: "+(r.did||0)+"/"+(r.total||0)+" akcji zastosowanych ✓ ("+new Date().toLocaleTimeString()+")"):("błąd: "+(r.error||"?"));'
        '  loadLoop();loadWatchdog();loadQueue();loadGaps();}catch(e){st.textContent="błąd: "+e;}btn.disabled=false;}'
        # ---- Na żywo: realny log koru (komendy URI, decyzje) ----
        'let koruLines=[];const koruTypes=new Set();let koruCmdOnly=false,koruLoopOnly=false;'
        'const KORU_LOOP=5;'  # ×N ≥ 5 = zapętlone (czerwone)
        'function koruAge(s){if(s==null)return "?";if(s<120)return Math.round(s)+"s";'
        ' if(s<7200)return Math.floor(s/60)+"min";return (s/3600).toFixed(1)+"h";}'
        'function koruSrc(p){return p?String(p).split("/").pop():"brak logu";}'
        'function renderKoruStatus(d){const el=document.getElementById("klogstatus");if(!el)return;'
        ' const st=(d&&d.status)||"unavailable",ctrl=(d&&d.controller)||"brak kontrolera",src=koruSrc(d&&d.log);'
        ' el.className="klogstatus "+st;'
        ' if(d&&d.live)el.textContent="live · "+src;'
        ' else if(st==="missing")el.textContent="brak logu · "+ctrl;'
        ' else if(d&&d.stale)el.textContent="stare "+koruAge(d.source_age_seconds)+" · "+ctrl;'
        ' else el.textContent=st+" · "+ctrl;'
        ' el.title="source="+(d&&d.log||"")+"; mtime="+(d&&d.source_mtime_local||"")+"; server="+(d&&d.server_time||"");}'
        'function koruRow(l){const r=document.createElement("div");r.className="krow"+(l.count>=KORU_LOOP?" loop":"");'
        ' const t=document.createElement("span");t.className="kt";t.textContent=l.last||l.time||"";'
        ' const ty=document.createElement("span");ty.className="kty kty-"+(l.type||"LOG");ty.textContent=(l.type||"LOG").slice(0,4);'
        ' const tx=document.createElement("span");tx.className="ktx"+(String(l.text||"").includes("$ ")?" cmd":"");tx.textContent=l.text||"";'
        ' const cn=document.createElement("span");'
        '  if(l.count>1){cn.className="kcount";cn.textContent="×"+l.count;cn.title="pierwszy "+(l.first||"?")+", ostatni "+(l.last||"?");}'
        ' r.append(t,ty,tx,cn);return r;}'
        'function renderKoruRows(){const box=document.getElementById("kloglist");if(!box)return;'
        ' const atBottom=box.scrollTop+box.clientHeight>=box.scrollHeight-40;'
        ' const rows=koruLines.filter(l=>{'
        '  if(koruCmdOnly&&!String(l.text||"").includes("$ "))return false;'
        '  if(koruLoopOnly&&!(l.count>=KORU_LOOP))return false;'
        '  if(koruTypes.size&&!koruTypes.has(l.type))return false;return true;});'
        ' box.replaceChildren(...rows.map(koruRow));'
        ' document.getElementById("klogcount").textContent=rows.length;'
        ' if(atBottom)box.scrollTop=box.scrollHeight;}'
        'function koruToggle(f,btn){const allBtn=document.querySelector(".klf[data-f=all]");'
        ' if(f==="all"){koruTypes.clear();koruCmdOnly=false;koruLoopOnly=false;'
        '  document.querySelectorAll(".klf").forEach(b=>b.classList.remove("on"));btn.classList.add("on");}'
        ' else{if(f==="cmd")koruCmdOnly=!koruCmdOnly;else if(f==="loop")koruLoopOnly=!koruLoopOnly;'
        '  else{koruTypes.has(f)?koruTypes.delete(f):koruTypes.add(f);}'
        '  btn.classList.toggle("on");if(allBtn)allBtn.classList.remove("on");'
        '  if(!koruCmdOnly&&!koruLoopOnly&&!koruTypes.size&&allBtn)allBtn.classList.add("on");}'
        ' renderKoruRows();}'
        'async function loadKoruLog(){try{'
        ' const d=await(await fetch("/api/work/koru-log?tail=200")).json();'
        ' renderKoruStatus(d);'
        ' koruLines=(d&&d.lines)||[];'
        ' document.getElementById("korulog").hidden=koruLines.length===0&&!((d&&d.status));renderKoruRows();'
        ' clearTimeout(loadKoruLog._t);loadKoruLog._t=setTimeout(loadKoruLog,2500);'
        '}catch(e){clearTimeout(loadKoruLog._t);loadKoruLog._t=setTimeout(loadKoruLog,6000);}}'
        'loadKoruLog();'
        # ---- Harmonogram: kalendarz nadchodzących uruchomień + edytowalny cron ----
        'async function loadCron(){try{'
        ' const d=await(await fetch("/api/work/cron")).json();'
        ' const sec=document.getElementById("cron");sec.hidden=false;'
        ' const list=document.getElementById("cron-list");'
        ' if(!d.ok){document.getElementById("cron-cal").textContent="";'
        '  list.textContent="cron:// niedostępny: "+(d.error||"zainstaluj urirun-connector-cron");return;}'
        ' const cal=d.calendar||{};const ents=d.entries||[];'
        ' document.getElementById("croncount").textContent=ents.length;'
        ' const cc=document.getElementById("cron-cal");cc.className="cron-cal";cc.textContent="";'
        ' const bd=cal.byDay||{};const days=Object.keys(bd).sort();'
        ' if(!days.length){const e=document.createElement("div");e.className="cal-day";'
        '  e.textContent="brak nadchodzących uruchomień";cc.append(e);}'
        ' days.forEach(dt=>{const col=document.createElement("div");col.className="cal-day";'
        '  const h=document.createElement("h4");h.textContent=dt;col.append(h);'
        '  bd[dt].slice(0,8).forEach(o=>{const r=document.createElement("div");r.className="cal-ev";'
        '   const t=document.createElement("span");t.className="ct";t.textContent=o.time+" ";'
        '   r.append(t,document.createTextNode(o.label||""));col.append(r);});cc.append(col);});'
        ' list.textContent="";'
        ' ents.forEach(e=>{const row=document.createElement("div");row.className="cron-row";'
        '  const s=document.createElement("span");s.className="csch";s.textContent=e.schedule;'
        '  const c=document.createElement("span");c.className="ccmd";c.textContent=(e.label?("["+e.label+"] "):"")+e.command;'
        '  const a=document.createElement("span");a.className="tk-act";'
        '  if(e.managed)a.append(mkTkBtn("Usuń",()=>cronRemove(e.id)));'
        '  else{const g=document.createElement("span");g.className="tsrc";g.textContent="systemowy";a.append(g);}'
        '  row.append(s,c,a);list.append(row);});'
        ' clearTimeout(loadCron._t);loadCron._t=setTimeout(loadCron,15000);'
        '}catch(e){clearTimeout(loadCron._t);loadCron._t=setTimeout(loadCron,20000);}}'
        'loadCron();'
        # ---- Signal outbox (signal://) ----
        'async function loadSignal(){try{'
        ' const d=await(await fetch("/api/work/signal")).json();'
        ' const msgs=(d&&d.messages)||[];const sec=document.getElementById("signal");'
        ' sec.hidden=false;document.getElementById("sigcount").textContent=msgs.length;'
        ' const list=document.getElementById("sig-list");list.textContent="";'
        ' msgs.slice().reverse().forEach(m=>{const r=document.createElement("div");r.className="sig-msg";'
        '  const t=document.createElement("span");t.className="sm";t.textContent=(m.mock?"[mock] ":"")+(m.message||"");'
        '  const to=document.createElement("span");to.className="sto2";to.textContent=m.to||"";'
        '  const del=document.createElement("button");del.className="sig-del";del.textContent="usuń (inverse)";'
        '   del.onclick=()=>sigDelete(m.id);'
        '  r.append(t,to,del);list.append(r);});'
        ' clearTimeout(loadSignal._t);loadSignal._t=setTimeout(loadSignal,10000);'
        '}catch(e){clearTimeout(loadSignal._t);loadSignal._t=setTimeout(loadSignal,20000);}}'
        'loadSignal();'
        # ---- Gdzie jestem / co robię (where://) ----
        'function whereImageSrc(url){if(!url)return"";'
        ' if(String(url).startsWith("data:"))return url;'
        ' const sep=String(url).includes("?")?"&":"?";return url+sep+"t="+Date.now();}'
        'async function loadWhere(){const m=document.getElementById("where-meta");try{'
        ' const d=await(await fetch("/api/work/where")).json();'
        ' const ni=d.node_identity||{};const disp=(d.display||{});'
        ' m.innerHTML="<span>host (skąd steruję): <b>"+((d.host||{}).hostname||"?")+"</b></span>"'
        '  +"<span>węzeł docelowy: <b>"+(d.node||"?")+"</b> ("+(ni.name||"?")+", "+(ni.routes||"?")+" tras)</span>"'
        '  +"<span>ekran węzła: <b>"+(disp.width||"?")+"×"+(disp.height||"?")+"</b></span>"'
        '  +"<span>na wierzchu: <b>"+(d.foreground||"?")+"</b></span>";'
        ' const img=document.getElementById("where-img");const warn=document.getElementById("where-shotwarn");'
        ' const cap=d.capture||{};'
        ' if(cap.url){img.src=whereImageSrc(cap.url);img.style.display="block";}else{img.style.display="none";}'
        # UCZCIWE flagowanie: capture.local===true => zrzut z HOSTA (fallback), nie z węzła
        ' if(cap.url){warn.style.display="none";}'
        '  else{warn.style.display="block";warn.textContent="⚠ brak zrzutu z węzła "+(d.node||"")+" (węzeł zwrócił ścieżkę bez bajtów)";}'
        ' const wins=document.getElementById("where-wins");wins.textContent="";'
        ' (d.windows||[]).forEach(w=>{const el=document.createElement("div");el.className="ww"+((w.title===d.foreground)?" fg":"");'
        '   el.textContent="• "+(w.title||JSON.stringify(w)).slice(0,60);wins.append(el);});'
        ' if(!(d.windows||[]).length){wins.textContent="(brak listy okien)";}'
        '}catch(e){m.textContent="błąd: "+e;}}'
        'loadWhere();'
        'async function sigSend(){const st=document.getElementById("sig-status");'
        ' const to=document.getElementById("sig-to").value.trim();const message=document.getElementById("sig-msg").value.trim();'
        ' if(!to||!message){st.textContent="podaj odbiorcę i treść";return;}st.textContent="wysyłam…";'
        ' try{const r=await(await fetch("/api/work/signal",{method:"POST",headers:{"Content-Type":"application/json"},'
        '   body:JSON.stringify({action:"send",to,message})})).json();'
        '  st.textContent=r.ok?("wysłano "+(r.mode==="mock"?"(mock)":"(signal-cli)")+" ✓ id="+(r.id||"")):("błąd: "+(r.error||"?"));'
        '  if(r.ok){document.getElementById("sig-msg").value="";loadSignal();}}catch(e){st.textContent="błąd: "+e;}}'
        'async function sigDelete(id){try{await fetch("/api/work/signal",{method:"POST",'
        '  headers:{"Content-Type":"application/json"},body:JSON.stringify({action:"delete",id})});loadSignal();}catch(e){}}'
        'async function ticketCreate(){const el=document.getElementById("nt-name");'
        ' const name=(el.value||"").trim();if(!name)return;el.disabled=true;'
        ' try{const r=await(await fetch("/api/work/ticket/create",{method:"POST",'
        '   headers:{"Content-Type":"application/json"},body:JSON.stringify({name})})).json();'
        '  if(r.ok){el.value="";if(typeof loadQueue==="function")loadQueue();}'
        '  else{alert("błąd: "+(r.error||"?"));}}catch(e){alert("błąd: "+e);}el.disabled=false;el.focus();}'
        'async function cronAdd(){const st=document.getElementById("cron-status");'
        ' const schedule=document.getElementById("cron-sch").value.trim();'
        ' const command=document.getElementById("cron-cmd").value.trim();'
        ' const label=document.getElementById("cron-lbl").value.trim();'
        ' if(!schedule||!command){st.textContent="podaj harmonogram i polecenie";return;}'
        ' st.textContent="dodaję…";'
        ' try{const r=await(await fetch("/api/work/cron",{method:"POST",'
        '   headers:{"Content-Type":"application/json"},body:JSON.stringify({action:"add",schedule,command,label})})).json();'
        '  st.textContent=r.ok?("dodano "+(r.cron||"")+" ✓ ("+new Date().toLocaleTimeString()+")"):("błąd: "+(r.error||"?"));'
        '  if(r.ok){document.getElementById("cron-cmd").value="";loadCron();}}catch(e){st.textContent="błąd: "+e;}}'
        'async function cronRemove(id){if(!id)return;'
        ' try{await fetch("/api/work/cron",{method:"POST",headers:{"Content-Type":"application/json"},'
        '  body:JSON.stringify({action:"remove",id})});loadCron();}catch(e){}}'
        'async function cronExport(fmt,mode){const st=document.getElementById("cron-status");'
        ' try{const q="/api/work/cron/export?fmt="+fmt+(mode?("&mode="+mode):"");'
        '  const d=await(await fetch(q)).json();'
        '  if(!d.ok){st.textContent="eksport: "+(d.error||"?");return;}'
        '  const text=d.ics||d.csv||"";const blob=new Blob([text],{type:d.contentType||"text/plain"});'
        '  const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download=d.filename||"cron-export";'
        '  document.body.appendChild(a);a.click();a.remove();'
        '  st.textContent="pobrano "+(d.filename||"")+" ("+(d.events!=null?d.events+" zdarzeń":Math.round((d.bytes||0))+" B")+")";'
        ' }catch(e){st.textContent="błąd eksportu: "+e;}}'
        '</script>'
        '</body></html>'
    )
