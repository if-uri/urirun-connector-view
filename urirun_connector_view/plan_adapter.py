# Author: Tom Sapletta · Part of the ifURI solution.
"""Map an nxdo TaskPlan into the work-plan.v1 the view renders (the NEXT lane).

nxdo generates the next engineering tasks (title/description/priority/type) from git history +
a strategy question; koru executes them. This adapter is the seam: nxdo's plan JSON in, the
view's NEXT lane out. Pure, dependency-free, testable without an LLM.
"""
from __future__ import annotations

from typing import Any


def next_from_nxdo(nxdo_plan: dict) -> list[dict]:
    """nxdo TaskPlan.to_dict() -> the view's NEXT items. Each task becomes a URI-shaped row
    (``task://<type>/command/do``) so the view speaks the same URI-process vocabulary."""
    items = []
    for t in nxdo_plan.get("tasks") or []:
        num = t.get("number")
        ttype = str(t.get("task_type") or "task").lower()
        pri = str(t.get("priority") or "").upper()
        items.append({
            "id": f"T-{num}" if num is not None else "T",
            "uri": f"task://{ttype}/command/do",
            "desc": (t.get("title") or "").strip()
                    + (f" — {t.get('description').strip()}" if t.get("description") else ""),
            "meta": " · ".join(x for x in (pri and f"priority {pri}", t.get("estimated_effort")) if x),
        })
    return items


def work_plan_from_nxdo(nxdo_plan: dict, *, now: list | None = None,
                        blocked: list | None = None) -> dict[str, Any]:
    """Assemble a full work-plan.v1 from an nxdo plan (NEXT) plus caller-supplied NOW/BLOCKED
    (which come from the live loop: koru's running task, release gates)."""
    return {
        "schema": "control/work-plan.v1",
        "generated_by": "nxdo",
        "model_used": nxdo_plan.get("model_used") or "",
        "summary": nxdo_plan.get("summary") or "",
        "now": list(now or []),
        "next": next_from_nxdo(nxdo_plan),
        "blocked": list(blocked or []),
    }
