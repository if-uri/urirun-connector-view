# Author: Tom Sapletta · Part of the ifURI solution.
"""urirun-connector-view — the ONE view of autonomous work, as a URI process.

Background autonomy (goal/koru/nxdo) is trustworthy only if it is legible. This connector
assembles the live work state — DONE (recent git commits), NEXT (an nxdo work-plan), BLOCKED
(gates), NOW (running agents) — and renders it as a single self-contained HTML page, servable
by the host dashboard as one URL that opens in any browser on any OS. It reports the loop that
runs it; nothing runs that this view can't show.

Built to URI_COMMAND_STANDARD / URI_NATIVE_CONNECTOR_CHECKLIST: lazy imports, handlers never
raise (urirun envelope), read-only queries in-process.
"""
from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path
from typing import Any

import urirun

from . import _urirun_compat

CONNECTOR_ID = "view"
conn = _urirun_compat.connector(CONNECTOR_ID, scheme="view")

_PLAN_ENV = "URIRUN_WORK_PLAN"                 # path to the nxdo work-plan.v1 JSON


def _ok(**kw: Any) -> dict[str, Any]:
    return urirun.ok(connector=CONNECTOR_ID, **kw)


def _fail(msg: str, action: str) -> dict[str, Any]:
    return urirun.fail(msg, connector=CONNECTOR_ID, action=action)


def _plan_path() -> Path:
    return Path(os.environ.get(_PLAN_ENV) or (Path(__file__).with_name("work.plan.json")))


def _load_plan() -> dict:
    try:
        return json.loads(_plan_path().read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001 - a missing plan is an empty plan, not an error
        return {}


def _recent_done(repo: str, limit: int) -> list[dict]:
    """DONE lane from git: recent commits as {uri-ish, desc, meta}. Read-only, never raises."""
    try:
        out = subprocess.run(
            ["git", "-C", repo, "log", f"-{int(limit)}", "--pretty=%h\x1f%s"],
            capture_output=True, text=True, timeout=8)
        rows = []
        for line in out.stdout.splitlines():
            h, _, subj = line.partition("\x1f")
            scope = subj.split(":", 1)[0] if ":" in subj else ""
            rows.append({"tag": "merged", "uri": scope or subj[:40],
                         "desc": subj[len(scope) + 1:].strip() if scope else subj, "meta": h})
        return rows
    except Exception:  # noqa: BLE001
        return []


def _latest_run_by_uri() -> dict:
    """Newest approve-run per item URI (from the dashboard's run records). Empty off-dashboard."""
    try:
        from urirun.host.work_runs import list_runs
        runs = list_runs(tail_lines=1)
    except Exception:  # noqa: BLE001 - runs are dashboard-side; the view degrades to the plan
        return {}
    by: dict = {}
    for r in runs:  # newest first
        uri = r.get("uri")
        if uri and "://" in str(uri) and uri not in by:
            by[uri] = r
    return by


def _fold_runs(now: list, done: list, blocked: list) -> tuple[list, list, list]:
    """An approved gate must REFLECT its run: running → NOW, exit 0 → DONE (gone from
    Blocked), failure → stays blocked with the exit code so the human can retry."""
    by = _latest_run_by_uri()
    kept = []
    for it in blocked:
        r = by.get(it.get("uri"))
        if not r:
            kept.append(it)
        elif r.get("running"):
            now = [*now, {**it, "tag": "approved", "meta": "running — see Runs panel"}]
        elif r.get("exit") == 0:
            done = [{"tag": "approved", "uri": it.get("uri"), "desc": it.get("desc"),
                     "meta": "approved run finished — exit 0"}, *done]
        else:
            kept.append({**it, "lastExit": r.get("exit")})
    return now, done, kept


def _state(repo: str, done_limit: int) -> dict:
    plan = _load_plan()
    now, nxt, blocked = plan.get("now") or [], plan.get("next") or [], plan.get("blocked") or []
    done = _recent_done(repo, done_limit) if repo else []
    now, done, blocked = _fold_runs(now, done, blocked)
    return {"now": now, "next": nxt, "done": done, "blocked": blocked,
            "counts": {"now": len(now), "next": len(nxt), "done": len(done), "blocked": len(blocked)},
            "generated_by": plan.get("generated_by") or "nxdo"}


@conn.handler("work/query/status", isolated=False,
              meta={"label": "The autonomous-work state: now/next/done/blocked (structured JSON)"})
def work_status(repo: str = "", done_limit: int = 8) -> dict[str, Any]:
    """Assemble the live work state a background loop (goal/koru/nxdo) is producing — the
    machine-readable backing for the one view. ``repo`` (a git dir) fills the DONE lane; the
    NEXT/NOW/BLOCKED lanes come from the nxdo work-plan (URIRUN_WORK_PLAN)."""
    try:
        return _ok(action="view-status", **_state(repo, int(done_limit)))
    except Exception as exc:  # noqa: BLE001
        return _fail(str(exc), "view-status")


@conn.handler("work/query/render", isolated=False,
              meta={"label": "Render the one view of autonomous work as a self-contained HTML page"})
def work_render(repo: str = "", done_limit: int = 8) -> dict[str, Any]:
    """The human view: one self-contained HTML page (no external deps) the dashboard serves at
    one URL, on any browser/OS. Regenerate it each loop cycle to reflect live state."""
    try:
        from urirun_connector_view.render import render_html
    except ImportError:
        from render import render_html  # type: ignore  # flat-module deploy
    try:
        html = render_html(_state(repo, int(done_limit)))
    except Exception as exc:  # noqa: BLE001
        return _fail(str(exc), "view-render")
    return _ok(action="view-render", contentType="text/html", html=html, bytes=len(html))


@conn.handler("work/plan/command/refresh", isolated=True,
              meta={"label": "Persist a new work plan (from nxdo) so the view shows the live NEXT lane"})
def plan_refresh(nxdo_plan: dict | None = None, now: list | None = None,
                 blocked: list | None = None) -> dict[str, Any]:
    """The seam the autonomous loop writes to: nxdo generates the plan (LLM, elsewhere), pipes
    its TaskPlan JSON here, and this maps it to work-plan.v1 and persists it (URIRUN_WORK_PLAN).
    NOW/BLOCKED come from the live loop (koru's running task, release gates). Mutating → isolated."""
    if not nxdo_plan:
        return _fail("nxdo_plan is required (an nxdo TaskPlan JSON)", "view-plan-refresh")
    try:
        from urirun_connector_view.plan_adapter import work_plan_from_nxdo
    except ImportError:
        from plan_adapter import work_plan_from_nxdo  # type: ignore  # flat-module deploy
    try:
        plan = work_plan_from_nxdo(nxdo_plan, now=now, blocked=blocked)
        _plan_path().write_text(json.dumps(plan, indent=1), encoding="utf-8")
    except Exception as exc:  # noqa: BLE001
        return _fail(str(exc), "view-plan-refresh")
    return _ok(action="view-plan-refresh", persisted=str(_plan_path()),
               next_count=len(plan["next"]))


def urirun_bindings() -> dict[str, Any]:
    return conn.bindings()

@conn.handler("view://host/doctor/query/report", isolated=True, meta={"label": "Connector readiness report"})
def doctor() -> dict[str, Any]:
    """Return a safe, read-only connector readiness report for CI smoke tests."""
    return {
        "ok": True,
        "connector": CONNECTOR_ID,
        "version": _connector_version(),
        "status": "ready",
    }


def _connector_version() -> str:
    try:
        from importlib.metadata import version

        return version("urirun-connector-view")
    except Exception:
        return "0.1.0"


def connector_manifest() -> dict[str, Any]:
    m = _urirun_compat.load_manifest(__package__) or {}
    try:
        from urirun_connectors_toolkit.connector_sdk import manifest_routes
        m["routes"] = manifest_routes(urirun_bindings())
    except Exception:  # noqa: BLE001
        pass
    return m


def main(argv: list[str] | None = None) -> int:
    return conn.cli(argv, manifest_prose=_urirun_compat.load_manifest(__package__))


if __name__ == "__main__":
    raise SystemExit(main())
