# Author: Tom Sapletta · Part of the ifURI solution.
from __future__ import annotations
import json
from urirun_connector_view import CONNECTOR_ID, urirun_bindings, work_render, work_status
from urirun_connector_view.render import render_html

ROUTES = {
    "view://host/work/query/status",
    "view://host/work/query/render",
    "view://host/work/plan/command/refresh",
    "view://host/doctor/query/report",
}

def test_bindings():
    b = urirun_bindings()["bindings"]
    assert set(b) == ROUTES
    json.dumps(urirun_bindings())
    assert b["view://host/work/query/status"]["adapter"] == "local-function"

def test_render_is_self_contained_html():
    html = render_html({"now": [], "next": [{"id":"T-1","uri":"release://x","desc":"do it"}],
                        "done": [], "blocked": [], "counts": {"now":0,"next":1,"done":0,"blocked":0}})
    assert html.startswith("<!doctype html>")
    assert "http://" not in html and "https://" not in html  # no external resources (CSP-safe)
    assert "release://x" in html and "T-1" in html

def test_status_returns_envelope():
    r = work_status(repo="", done_limit=3)
    assert r["ok"] is True and "counts" in r

def test_render_returns_html_envelope():
    r = work_render(repo="")
    assert r["ok"] is True and r["contentType"] == "text/html" and r["html"].startswith("<!doctype")

def test_grants_board_has_action_buttons():
    html = render_html({"now": [], "next": [], "done": [], "blocked": [], "counts": {}})
    assert "Trwałe odblokowania" in html
    assert "loadUnblocks" in html and "copyLedgerPath" in html
    assert "scrollToGrants" in html and "refreshAll" in html
    assert "grant-btn" in html


def test_escaping_prevents_injection():
    html = render_html({"next":[{"uri":"x","desc":"<script>alert(1)</script>"}],
                        "counts":{"next":1}})
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;" in html


def test_ticket_history_uses_theme_contrast_classes():
    html = render_html({"now": [], "next": [], "done": [], "blocked": [], "counts": {}})
    assert "#hist-content{color:var(--ink)" in html
    assert "hist-empty" in html and "hist-tab" in html
    assert 'style=\\"color:#222\\"' not in html


def test_where_data_uri_preview_is_not_cache_busted():
    html = render_html({"now": [], "next": [], "done": [], "blocked": [], "counts": {}})
    assert 'function whereImageSrc(url)' in html
    assert 'startsWith("data:"))return url' in html
    assert 'img.src=whereImageSrc(cap.url)' in html
    assert 'img.src=cap.url+"&t="+Date.now()' not in html


def test_nxdo_plan_maps_to_work_plan_and_renders():
    from urirun_connector_view.plan_adapter import work_plan_from_nxdo, next_from_nxdo
    from urirun_connector_view.render import render_html
    nxdo = {"project_name": "if-uri", "summary": "ship the release chain", "model_used": "qwen",
            "tasks": [
                {"number": 1, "title": "Publish dep chain", "description": "contract → flow → urirun",
                 "priority": "HIGH", "task_type": "CHORE"},
                {"number": 2, "title": "Fix persist-across-restart", "priority": "MEDIUM", "task_type": "BUG"},
            ]}
    nxt = next_from_nxdo(nxdo)
    assert nxt[0]["id"] == "T-1" and nxt[0]["uri"] == "task://chore/command/do"
    assert "priority HIGH" in nxt[0]["meta"] and "Publish dep chain" in nxt[0]["desc"]
    wp = work_plan_from_nxdo(nxdo, blocked=[{"uri":"release://urirun","desc":"dep-health"}])
    assert wp["schema"] == "control/work-plan.v1" and len(wp["next"]) == 2 and len(wp["blocked"]) == 1
    html = render_html({"now":[], "next":wp["next"], "done":[], "blocked":wp["blocked"],
                        "counts":{"now":0,"next":2,"done":0,"blocked":1}})
    assert "Publish dep chain" in html and "task://chore/command/do" in html


def test_fold_runs_reflects_run_outcomes(monkeypatch):
    from urirun_connector_view import core
    blocked = [{"uri": "a://ok", "desc": "d1", "approve": {"cmd": "x"}},
               {"uri": "b://fail", "desc": "d2", "approve": {"cmd": "y"}},
               {"uri": "c://live", "desc": "d3", "approve": {"cmd": "z"}},
               {"uri": "d://untouched", "desc": "d4"}]
    monkeypatch.setattr(core, "_latest_run_by_uri", lambda: {
        "a://ok": {"exit": 0, "running": False},
        "b://fail": {"exit": 1, "running": False},
        "c://live": {"exit": None, "running": True}})
    now, done, kept = core._fold_runs([], [], blocked)
    assert [i["uri"] for i in kept] == ["b://fail", "d://untouched"]
    assert kept[0]["lastExit"] == 1
    assert now[0]["uri"] == "c://live" and "running" in now[0]["meta"]
    assert done[0]["uri"] == "a://ok" and done[0]["tag"] == "approved"


def test_failed_gate_renders_retry_button():
    html = render_html({"now": [], "next": [], "done": [], "blocked": [
        {"uri": "b://fail", "desc": "d", "approve": {"cmd": "y"}, "lastExit": 1}],
        "counts": {"now": 0, "next": 0, "done": 0, "blocked": 1}})
    assert "Retry →" in html and "last attempt failed (exit 1)" in html


def test_debug_state_and_snapshot(tmp_path, monkeypatch):
    monkeypatch.setenv("URIRUN_DEBUG_DIR", str(tmp_path / "dbg"))
    from urirun_connector_view import debug as dbg
    st = dbg.state_full()
    assert st["ok"] and st["state"]["schema"] == "debug/state.v1"
    assert {"host", "work", "runs", "errors", "nodes"} <= set(st["state"])
    snap = dbg.snapshot_create(label="Test Ticket!")
    assert snap["ok"] and snap["path"].endswith(".json") and "test-ticket" in snap["path"].lower()
    lst = dbg.snapshot_list()
    assert lst["ok"] and lst["snapshots"][0]["path"] == snap["path"]


def test_debug_admin_token_resolves_only_a_reference(monkeypatch):
    from urirun_connector_view import debug as dbg
    monkeypatch.setenv("URIRUN_DEBUG_ADMIN_TOKEN", "mesh-admin-secret")
    monkeypatch.setenv("URIRUN_DEBUG_ADMIN_TOKEN_REF", "getv://URIRUN_DEBUG_ADMIN_TOKEN")
    assert dbg._admin_token() == "mesh-admin-secret"
    monkeypatch.setenv("URIRUN_DEBUG_ADMIN_TOKEN_REF", "literal-token")
    try:
        dbg._admin_token()
    except RuntimeError as error:
        assert str(error) == "debug_admin_token_ref_invalid"
    else:
        raise AssertionError("literal token reference must be rejected")
