"""Planted-problem fixture: the base side of a change (quality gates tests)."""

import subprocess


def handler(request):
    return {"ok": True, "path": request}


def summarise(rows):
    total = 0
    count = 0
    for row in rows:
        if row is None:
            continue
        value = row.get("value", 0)
        if value < 0:
            value = -value
        total += value
        count += 1
    average = total / count if count else 0
    smallest = min((r.get("value", 0) for r in rows if r), default=0)
    largest = max((r.get("value", 0) for r in rows if r), default=0)
    spread = largest - smallest
    label = "wide" if spread > 100 else "narrow"
    return {"total": total, "count": count, "average": average, "spread": spread, "label": label}


def run_report(command):
    # planted: security_patterns_diff (shell=True)
    return subprocess.run(command, shell=True, check=False)
