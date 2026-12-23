"""Which files are tests, for every check that treats them apart. A leaf module: it
imports nothing of the project, so any of them can use it."""

from __future__ import annotations

import re
from pathlib import PurePosixPath

_JS_TEST = re.compile(r"[._](?:test|spec)\.[cm]?[jt]sx?$")


def is_test_path(rel: str) -> bool:
    p = PurePosixPath(rel)
    name = p.name
    return (
        (p.parts and p.parts[0] in ("tests", "test", "__tests__"))
        or (name.startswith("test_") and name.endswith(".py"))
        or name.endswith("_test.py")
        or _JS_TEST.search(name) is not None
        # Gradle's test source sets: app/src/test/..., app/src/androidTest/...
        or (name.endswith((".kt", ".java")) and ("test" in p.parts or "androidTest" in p.parts))
    )
