# Author: Tom Sapletta · Part of the ifURI solution.
from __future__ import annotations
import json
from urirun_connector_view import CONNECTOR_ID, urirun_bindings, work_render, work_status
from urirun_connector_view.render import render_html

ROUTES = {"view://host/work/query/status", "view://host/work/query/render"}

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

def test_escaping_prevents_injection():
    html = render_html({"next":[{"uri":"x","desc":"<script>alert(1)</script>"}],
                        "counts":{"next":1}})
    assert "<script>alert(1)</script>" not in html and "&lt;script&gt;" in html
