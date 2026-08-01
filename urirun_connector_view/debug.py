# Author: Tom Sapletta · Part of the ifURI solution.
"""debug:// — one-call state dumps for debugging and ticket creation.

Collects EVERYTHING relevant in one JSON: work lanes, approve-runs (with log tails),
recent error records, registered nodes, host/urirun versions. Served two ways:
``state/query/full`` returns it (the dashboard's copy-to-clipboard), and
``snapshot/command/create`` persists it under ``~/.urirun/host-dashboard/debug/``
so a later ticket can attach the exact state at failure time. Every collector is
guarded — a broken section becomes {"error": …}, never a crash.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any

import urirun

CONNECTOR_ID = "debug"
conn = urirun.connector(CONNECTOR_ID, scheme="debug")

_DEBUG_DIR_ENV = "URIRUN_DEBUG_DIR"


def _debug_dir() -> Path:
    d = Path(os.environ.get(_DEBUG_DIR_ENV) or "~/.urirun/host-dashboard/debug").expanduser()
    d.mkdir(parents=True, exist_ok=True)
    return d


def _guard(fn):
    try:
        return fn()
    except Exception as exc:  # noqa: BLE001 - a broken section must not break the dump
        return {"error": str(exc)}


def _tail_jsonl(path: str, limit: int) -> list:
    p = Path(path).expanduser()
    if not p.exists():
        return []
    rows = p.read_text(encoding="utf-8", errors="replace").strip().splitlines()[-limit:]
    out = []
    for line in rows:
        try:
            out.append(json.loads(line))
        except ValueError:
            out.append({"raw": line[:400]})
    return out


def full_state(repo: str = "", tail_lines: int = 80) -> dict[str, Any]:
    """The whole debuggable state in one dict (schema debug/state.v1)."""
    import platform

    def _work():
        from urirun_connector_view.core import _state
        return _state(repo, 8)

    def _runs():
        from urirun.host.work_runs import list_runs
        return list_runs(tail_lines=int(tail_lines))

    def _urirun_version():
        import importlib.metadata as m
        return m.version("urirun")

    def _nodes():
        return json.loads(Path("~/.urirun/nodes.json").expanduser().read_text(encoding="utf-8"))

    return {
        "schema": "debug/state.v1",
        "generated": time.time(),
        "host": _guard(lambda: {"python": sys.version.split()[0], "platform": platform.platform(),
                                "urirun": _guard(_urirun_version)}),
        "work": _guard(_work),
        "runs": _guard(_runs),
        "errors": _guard(lambda: _tail_jsonl("~/.urirun/errors.jsonl", 20)),
        "nodes": _guard(_nodes),
    }


@conn.handler("state/query/full", isolated=False,
              meta={"label": "Full debuggable state as one JSON (work lanes, runs+logs, errors, nodes)"})
def state_full(repo: str = "", tail_lines: int = 80) -> dict[str, Any]:
    """Everything a debugging session needs, in one read-only call — what the /work
    'copy state' button serves."""
    try:
        return urirun.ok(connector=CONNECTOR_ID, action="debug-state", state=full_state(repo, tail_lines))
    except Exception as exc:  # noqa: BLE001
        return urirun.fail(str(exc), connector=CONNECTOR_ID, action="debug-state")


@conn.handler("snapshot/command/create", isolated=False,
              meta={"label": "Persist a debug snapshot (JSON dump) for a future ticket"})
def snapshot_create(repo: str = "", label: str = "") -> dict[str, Any]:
    """Write the full state to ``~/.urirun/host-dashboard/debug/snapshot-<ts>[-label].json``
    — the attachment for a ticket filed later."""
    try:
        state = full_state(repo)
        slug = "".join(c if c.isalnum() else "-" for c in label)[:40].strip("-")
        name = "snapshot-" + time.strftime("%Y%m%dT%H%M%S") + (f"-{slug}" if slug else "") + ".json"
        path = _debug_dir() / name
        body = json.dumps(state, ensure_ascii=False, indent=1, default=str)
        path.write_text(body, encoding="utf-8")
        return urirun.ok(connector=CONNECTOR_ID, action="debug-snapshot", path=str(path),
                         bytes=len(body), sections=sorted(state.keys()))
    except Exception as exc:  # noqa: BLE001
        return urirun.fail(str(exc), connector=CONNECTOR_ID, action="debug-snapshot")


@conn.handler("snapshot/query/list", isolated=False,
              meta={"label": "List persisted debug snapshots (newest first)"})
def snapshot_list(limit: int = 20) -> dict[str, Any]:
    try:
        rows = sorted(_debug_dir().glob("snapshot-*.json"), reverse=True)[:int(limit)]
        return urirun.ok(connector=CONNECTOR_ID, action="debug-snapshots",
                         snapshots=[{"path": str(p), "bytes": p.stat().st_size} for p in rows])
    except Exception as exc:  # noqa: BLE001
        return urirun.fail(str(exc), connector=CONNECTOR_ID, action="debug-snapshots")


# --- mesh reporting: encrypted debug reports for users who can't run the app --------
# send: snapshot → PLAINTEXT copy in the local outbox (the host/agent reads it to file
# ticket://) → Fernet-encrypted blob POSTed over TLS to the mesh relay. pull: the host
# lists/downloads reports by client IP from the last day, then DELETES the mesh session
# (pull-then-delete: nothing lingers; a new report starts a new session).
_MESH_URL_ENV = "URIRUN_DEBUG_MESH_URL"
_MESH_DEFAULT = "https://mesh.urirun.com/api/debug"
_ADMIN_TOKEN_REF = "getv://URIRUN_DEBUG_ADMIN_TOKEN"


def _mesh_url() -> str:
    return os.environ.get(_MESH_URL_ENV) or _MESH_DEFAULT


def _report_key() -> bytes:
    """Fernet key for report payloads: URIRUN_DEBUG_KEY, else generated once locally."""
    env = os.environ.get("URIRUN_DEBUG_KEY")
    if env:
        return env.encode()
    kf = _debug_dir() / "report.key"
    if not kf.exists():
        from cryptography.fernet import Fernet
        kf.write_bytes(Fernet.generate_key())
        kf.chmod(0o600)
    return kf.read_bytes()


def _admin_token() -> str:
    reference = os.environ.get("URIRUN_DEBUG_ADMIN_TOKEN_REF", _ADMIN_TOKEN_REF).strip()
    if not reference.startswith(("getv://", "secret://", "{getv:", "{secret:")):
        raise RuntimeError("debug_admin_token_ref_invalid")
    try:
        return urirun.resolve_secret(
            reference,
            secret_allow=os.environ.get("URIRUN_SECRET_ALLOW", _ADMIN_TOKEN_REF),
        )
    except KeyError:
        return ""
    except PermissionError as error:
        raise RuntimeError("debug_admin_token_ref_denied") from error


def _mesh_post(path: str, payload: dict, *, admin: bool = False) -> dict:
    from urllib.request import Request, urlopen
    headers = {"Content-Type": "application/json"}
    if admin:  # pull/session-delete are admin-gated on the relay (X-Mesh-Token)
        tok = _admin_token()
        if tok:
            headers["X-Mesh-Token"] = tok
    req = Request(_mesh_url() + path, data=json.dumps(payload).encode("utf-8"), headers=headers)
    with urlopen(req, timeout=15) as resp:  # noqa: S310 - operator-configured TLS relay
        return json.loads(resp.read().decode("utf-8"))


@conn.handler("report/command/send", isolated=False,
              meta={"label": "Encrypt a debug snapshot and send to the mesh relay (plaintext copy stays in the local outbox)"})
def report_send(repo: str = "", label: str = "", contact: str = "") -> dict[str, Any]:
    """For a user whose app won't start: dump state, keep a local plaintext copy in the
    outbox (exactly what the host will see — the source for ticket://), encrypt (Fernet)
    and ship over TLS. Unreachable mesh → status 'queued'; nothing is lost or sent twice."""
    try:
        from cryptography.fernet import Fernet
        report = {"schema": "debug/report.v1", "label": label, "contact": contact,
                  "state": full_state(repo)}
        body = json.dumps(report, ensure_ascii=False, default=str)
        rid = time.strftime("%Y%m%dT%H%M%S") + "-" + (("".join(c for c in label if c.isalnum())[:24]) or "report")
        outbox = _debug_dir() / "outbox"
        outbox.mkdir(exist_ok=True)
        (outbox / f"{rid}.json").write_text(body, encoding="utf-8")  # host-side copy
        cipher = Fernet(_report_key()).encrypt(body.encode("utf-8")).decode("ascii")
        try:
            ack = _mesh_post("/report", {"reportId": rid, "payload": cipher})
            status = "sent" if ack.get("ok") else f"mesh rejected: {ack.get('error')}"
        except Exception as exc:  # noqa: BLE001 - an offline user is the POINT of this route
            status = f"queued (mesh unreachable: {exc})"
        return urirun.ok(connector=CONNECTOR_ID, action="debug-report-send", reportId=rid,
                         status=status, localCopy=str(outbox / f"{rid}.json"), encrypted=True)
    except Exception as exc:  # noqa: BLE001
        return urirun.fail(str(exc), connector=CONNECTOR_ID, action="debug-report-send")


@conn.handler("report/query/pull", isolated=False,
              meta={"label": "Host: pull encrypted reports for a client IP (last day), then DELETE the mesh session"})
def report_pull(ip: str = "", hours: int = 24) -> dict[str, Any]:
    """Host-side retrieval: fetch reports the mesh holds for ``ip`` within ``hours``,
    decrypt with the shared key into the local outbox — then delete the mesh session,
    so the next report starts a fresh one (pull-then-delete)."""
    if not ip:
        return urirun.fail("ip is required", connector=CONNECTOR_ID, action="debug-report-pull")
    try:
        from cryptography.fernet import Fernet
        got = _mesh_post("/pull", {"ip": ip, "hours": int(hours)}, admin=True)
        if not got.get("ok"):
            return urirun.fail(got.get("error") or "mesh pull failed",
                               connector=CONNECTOR_ID, action="debug-report-pull")
        f = Fernet(_report_key())
        outbox = _debug_dir() / "outbox"
        outbox.mkdir(exist_ok=True)
        saved = []
        for rep in got.get("reports") or []:
            body = f.decrypt(rep["payload"].encode("ascii")).decode("utf-8")
            p = outbox / f"pulled-{rep.get('reportId', 'x')}.json"
            p.write_text(body, encoding="utf-8")
            saved.append(str(p))
        _mesh_post("/session/delete", {"ip": ip}, admin=True)
        return urirun.ok(connector=CONNECTOR_ID, action="debug-report-pull",
                         pulled=len(saved), saved=saved, sessionDeleted=True)
    except Exception as exc:  # noqa: BLE001
        return urirun.fail(str(exc), connector=CONNECTOR_ID, action="debug-report-pull")


def urirun_bindings() -> dict[str, Any]:
    return conn.bindings()
