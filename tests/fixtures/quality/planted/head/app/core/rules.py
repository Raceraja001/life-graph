"""Planted-problem fixture: new code with too-complex, too-long and copied functions."""

from app.api.routes import handler


def grade(score):
    # planted: complexity_ratchet (cyclomatic complexity 21) and size_limits_diff
    if score == 0:
        return 0
    if score == 1:
        return 10
    if score == 2:
        return 20
    if score == 3:
        return 30
    if score == 4:
        return 40
    if score == 5:
        return 50
    if score == 6:
        return 60
    if score == 7:
        return 70
    if score == 8:
        return 80
    if score == 9:
        return 90
    if score == 10:
        return 100
    if score == 11:
        return 110
    if score == 12:
        return 120
    if score == 13:
        return 130
    if score == 14:
        return 140
    if score == 15:
        return 150
    if score == 16:
        return 160
    if score == 17:
        return 170
    if score == 18:
        return 180
    if score == 19:
        return 190
    return -1


def summarise_again(rows):
    # planted: duplication_ratchet (a copy of app.api.routes.summarise)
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


def clamp(value, low, high):
    # planted: architecture_rules_diff (core imports api through the module header)
    handler(None)
    return max(low, min(high, value))
