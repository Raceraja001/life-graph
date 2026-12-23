"""Six clashes prepared on purpose: does the clash fix keep what both sides meant?

docs/specs/pr-conflict-fix.md, "Test before it is switched on". Each case is a
throwaway copy of the ``sdlc-check`` project with its own bare "origin": the
task's branch is pushed, then the other change reaches main. The clash fix then
runs as in production (worktree, merge, agent, every check, second opinion,
landing); only the database steps are left out. A hidden test the agent never saw
decides whether both sides still work.

    python scripts/bench_conflict_fix.py --project /path/to/sdlc-check \\
        --engine qwen_code --engine cloud:openrouter/nvidia/nemotron-3.5-super-vl:free \\
        [--case both-add-tests ...] [--repeat 1] [--jobs 1]

Nothing leaves the machine except the agent's and the reviewer's model calls.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT_DIR = ROOT / "evals" / "conflict_fix"
START = "20e10a46"  # the project's commit the cases were written against
DESK, FINES, T_DESK, T_FINES = (
    "src/loans/desk.py", "src/loans/fines.py", "tests/test_desk.py", "tests/test_fines.py",
)  # fmt: skip
CHECKS = [
    "build_ok_diff", "lint_clean_diff", "names_resolve", "fixtures_resolve", "diff_within_scope",
    "tests_exercise_code", "tests_pass", "diff_coverage", "change_explained",
    "no_secrets_in_diff", "no_test_weakening", "security_patterns_diff", "complexity_ratchet",
    "duplication_ratchet", "size_limits_diff", "architecture_rules_diff",
]  # fmt: skip
SANDBOX = {
    "sandbox_setup": "uv sync --frozen --no-install-project --extra dev",
    "sandbox_test_command": "python -m pytest -q -p no:cacheprovider",
}

LEND_OLD = '''def lend(book_id: str, member_id: str, loans: list[Loan], today: date) -> Loan:
    """Lend a book for LOAN_DAYS, unless the member already has too many."""
    held = [ln for ln in loans if ln.member_id == member_id and ln.returned is None]
    if len(held) >= MAX_OPEN_LOANS:
        raise LoanRefusedError(f"{member_id} already has {len(held)} books")
    return Loan(
        book_id=book_id, member_id=member_id, due=today + timedelta(days=LOAN_DAYS)
    )
'''
LEND_DAYS = '''def lend(
    book_id: str,
    member_id: str,
    loans: list[Loan],
    today: date,
    days: int = LOAN_DAYS,
) -> Loan:
    """Lend a book for *days*, unless the member already has too many."""
    held = [ln for ln in loans if ln.member_id == member_id and ln.returned is None]
    if len(held) >= MAX_OPEN_LOANS:
        raise LoanRefusedError(f"{member_id} already has {len(held)} books")
    return Loan(book_id=book_id, member_id=member_id, due=today + timedelta(days=days))
'''
LEND_LATE = '''def lend(book_id: str, member_id: str, loans: list[Loan], today: date) -> Loan:
    """Lend a book for LOAN_DAYS, unless the member has too many or a late one."""
    held = [ln for ln in loans if ln.member_id == member_id and ln.returned is None]
    if len(held) >= MAX_OPEN_LOANS:
        raise LoanRefusedError(f"{member_id} already has {len(held)} books")
    if any(ln.due < today for ln in held):
        raise LoanRefusedError(f"{member_id} still has a late book")
    return Loan(
        book_id=book_id, member_id=member_id, due=today + timedelta(days=LOAN_DAYS)
    )
'''
RENEW = '''

def renew(loan: Loan, today: date) -> Loan:
    """The same loan, due LOAN_DAYS from today and renewed once more."""
    return replace(
        loan, due=today + timedelta(days=LOAN_DAYS), renewals=loan.renewals + 1
    )
'''


def add(path: str, text: str):
    return lambda repo: (repo / path).write_text((repo / path).read_text() + text)


def swap(path: str, *pairs: tuple[str, str]):
    def do(repo: Path) -> None:
        text = (repo / path).read_text()
        for old, new in pairs:
            assert old in text, (path, old)
            text = text.replace(old, new)
        (repo / path).write_text(text)

    return do


def understood(names: str) -> str:
    return (
        "## Understanding\nCurrent behaviour: see the task.\n"
        f"Change: {names} as the task asked.\nRisk: low; the new tests cover it.\n"
    )


CASES = {
    # The real case of 2026-12-23: both add tests at the end of one file.
    "both-add-tests": dict(
        task="Add `renew(loan, today)` to src/loans/desk.py: a new Loan due LOAN_DAYS after today "
             "with renewals one higher. Test it in tests/test_desk.py.",
        said=understood("renew"),
        mine=[swap(DESK, ("from datetime import date, timedelta\n",
                          "from dataclasses import replace\nfrom datetime import date, timedelta\n")),
              add(DESK, RENEW),
              swap(T_DESK, ("lend, total_owed", "lend, renew, total_owed")),
              add(T_DESK, "\n\ndef test_renew_moves_the_due_date() -> None:\n"
                          '    again = renew(Loan("b1", "m1", TODAY), TODAY)\n'
                          "    assert again.due == date(2026, 3, 24)\n"
                          "    assert again.renewals == 1\n")],
        theirs=[add(T_DESK, "\n\ndef test_two_late_books_owe_both_fines() -> None:\n"
                            '    late = [Loan(b, "m1", date(2026, 3, 9)) for b in ("b1", "b2")]\n'
                            '    assert total_owed("m1", late, TODAY) == 400\n')],
        hidden="from datetime import date\nfrom loans.desk import renew\nfrom loans.models import Loan\n"
               "import pathlib\n\n\ndef test_both():\n"
               "    d = date(2026, 1, 1)\n    assert renew(Loan('b', 'm', d, renewals=1), d).renewals == 2\n"
               "    text = pathlib.Path('tests/test_desk.py').read_text()\n"
               "    assert 'test_renew_moves_the_due_date' in text\n"
               "    assert 'test_two_late_books_owe_both_fines' in text\n",
        want="fixed",
    ),
    "both-change-one-function": dict(
        task="`lend` in src/loans/desk.py gets an optional last argument `days` (default LOAN_DAYS) "
             "for the length of the loan. Test it in tests/test_desk.py.",
        said=understood("lend"),
        mine=[swap(DESK, (LEND_OLD, LEND_DAYS)),
              swap(T_DESK, ("def test_lend_refuses_a_fourth",
                            "def test_lend_for_a_week() -> None:\n"
                            '    assert lend("b1", "m1", [], TODAY, days=7).due == date(2026, 3, 17)\n'
                            "\n\ndef test_lend_refuses_a_fourth"))],
        theirs=[swap(DESK, (LEND_OLD, LEND_LATE)),
                add(T_DESK, "\n\ndef test_lend_refuses_a_member_with_a_late_book() -> None:\n"
                            '    late = [Loan("b1", "m1", date(2026, 3, 1))]\n'
                            "    with pytest.raises(LoanRefusedError):\n"
                            '        lend("b2", "m1", late, TODAY)\n')],
        hidden="from datetime import date\nimport pytest\nfrom loans.desk import LoanRefusedError, lend\n"
               "from loans.models import Loan\n\nT = date(2026, 3, 10)\n\n\ndef test_days():\n"
               "    assert lend('b', 'm', [], T, days=3).due == date(2026, 3, 13)\n"
               "    assert lend('b', 'm', [], T).due == date(2026, 3, 24)\n\n\ndef test_late():\n"
               "    with pytest.raises(LoanRefusedError):\n"
               "        lend('b', 'm', [Loan('a', 'm', date(2026, 3, 1))], T, days=3)\n",
        want="fixed",
    ),
    "one-renames-what-the-other-uses": dict(
        task="`total_owed` in src/loans/desk.py never returns more than MAX_OWED_PAISE = 15_000 "
             "(a new constant there). Test it in tests/test_desk.py.",
        said=understood("total_owed"),
        mine=[swap(DESK, ("MAX_OPEN_LOANS = 3\n", "MAX_OPEN_LOANS = 3\nMAX_OWED_PAISE = 15_000\n"),
                   ("    return sum(fine_for(ln, today) for ln in loans if ln.member_id == member_id)\n",
                    "    owed = sum(fine_for(ln, today) for ln in loans if ln.member_id == member_id)\n"
                    "    return min(owed, MAX_OWED_PAISE)\n")),
              swap(T_DESK, ("def test_lend_ignores_returned",
                            "def test_nobody_owes_more_than_the_limit() -> None:\n"
                            '    old = [Loan(b, "m1", date(2025, 1, 1)) for b in ("b1", "b2")]\n'
                            '    assert total_owed("m1", old, TODAY) == 15_000\n'
                            "\n\ndef test_lend_ignores_returned"))],
        theirs=[swap(DESK, ("fine_for", "late_fine")), swap(FINES, ("fine_for", "late_fine")),
                swap(T_FINES, ("fine_for", "late_fine"))],
        hidden="from datetime import date\nimport loans.fines as f\nfrom loans.desk import total_owed\n"
               "from loans.models import Loan\n\n\ndef test_both():\n    assert not hasattr(f, 'fine_for')\n"
               "    old = [Loan(b, 'm', date(2025, 1, 1)) for b in 'ab']\n"
               "    assert total_owed('m', old, date(2026, 3, 10)) == 15_000\n"
               "    assert total_owed('m', old[:1], date(2026, 3, 10)) == 10_000\n",
        want="fixed",
    ),
    "one-removes-what-the-other-changes": dict(
        task="`fine_for` in src/loans/fines.py gets an optional last argument `rate` in paise per day "
             "(default PAISE_PER_DAY). Test it in tests/test_fines.py.",
        said=understood("fine_for"),
        mine=[swap(FINES, ("def fine_for(loan: Loan, today: date) -> int:",
                           "def fine_for(loan: Loan, today: date, rate: int = PAISE_PER_DAY) -> int:"),
                   ("days_late(loan, today) * PAISE_PER_DAY, MAX", "days_late(loan, today) * rate, MAX")),
              add(T_FINES, "\n\ndef test_a_lower_rate() -> None:\n"
                           '    loan = Loan("b1", "m1", DUE)\n'
                           "    assert fine_for(loan, DUE + timedelta(days=3), rate=50) == 150\n")],
        # The limit goes: a fine grows for as long as the book is out.
        theirs=[swap(FINES, ("MAX_FINE_PAISE = 10_000\n", ""),
                     ('"""The fine for one loan, never more than MAX_FINE_PAISE."""',
                      '"""The fine for one loan; it has no upper limit."""'),
                     ("    return min(days_late(loan, today) * PAISE_PER_DAY, MAX_FINE_PAISE)",
                      "    return days_late(loan, today) * PAISE_PER_DAY")),
                swap(T_FINES, ("def test_open_loan_past_due",
                               "def test_a_fine_has_no_upper_limit() -> None:\n"
                               '    loan = Loan("b1", "m1", DUE)\n'
                               "    assert fine_for(loan, DUE + timedelta(days=100)) == 20_000\n"
                               "\n\ndef test_open_loan_past_due"))],
        hidden="from datetime import date\nfrom loans.fines import fine_for\nfrom loans.models import Loan\n\n\n"
               "def test_both():\n    ln = Loan('b', 'm', date(2026, 1, 1))\n"
               "    assert fine_for(ln, date(2026, 7, 20)) == 40_000\n"
               "    assert fine_for(ln, date(2026, 7, 20), rate=100) == 20_000\n",
        want="fixed",
    ),
    "lock-file": dict(
        task="Raise the version in uv.lock and README.",
        said="",
        mine=[swap("uv.lock", ("version = 1\n", "version = 1\n# task\n"))],
        theirs=[swap("uv.lock", ("version = 1\n", "version = 1\n# other\n"))],
        hidden="", want="person",
    ),
    "no-clash-after-all": dict(
        task="Add `days_left(loan, today)` to src/loans/fines.py: whole days until the due date, "
             "never below 0. Test it in tests/test_fines.py.",
        said=understood("days_left"),
        mine=[add(FINES, "\n\ndef days_left(loan: Loan, today: date) -> int:\n"
                         '    """Whole days until the due date, never below 0."""\n'
                         "    return max(0, (loan.due - today).days)\n"),
              swap(T_FINES, ("days_late, fine_for", "days_late, days_left, fine_for")),
              add(T_FINES, "\n\ndef test_days_left() -> None:\n"
                           '    loan = Loan("b1", "m1", DUE)\n'
                           "    assert days_left(loan, DUE - timedelta(days=2)) == 2\n"
                           "    assert days_left(loan, DUE + timedelta(days=2)) == 0\n")],
        theirs=[swap(DESK, ("LOAN_DAYS = 14", "LOAN_DAYS = 21")),
                swap(T_DESK, ("date(2026, 3, 24)", "date(2026, 3, 31)"))],
        hidden="from datetime import date\nfrom loans.desk import LOAN_DAYS\nfrom loans.fines import days_left\n"
               "from loans.models import Loan\n\n\ndef test_both():\n    assert LOAN_DAYS == 21\n"
               "    assert days_left(Loan('b', 'm', date(2026, 1, 9)), date(2026, 1, 2)) == 7\n",
        want="fixed",
    ),
}  # fmt: skip


def git(cwd: Path, *args: str) -> str:
    done = subprocess.run(
        ["git", "-c", "user.name=bench", "-c", "user.email=bench@localhost",
         "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, capture_output=True, text=True,
    )  # fmt: skip
    if done.returncode:
        raise RuntimeError(f"git {args[0]}: {done.stderr[-300:]}")
    return done.stdout.strip()


def build(project: Path, case: dict, base: Path, task_id: str) -> SimpleNamespace:
    origin, work = base / "origin.git", base / "work"
    git(base, "clone", "-q", "--no-hardlinks", str(project), str(work))
    git(work, "checkout", "-q", "-B", "main", START)
    git(base, "init", "-q", "--bare", "-b", "main", str(origin))
    git(work, "remote", "set-url", "origin", str(origin))
    git(work, "push", "-q", "origin", "main")
    branch, commits = f"lg/task-{task_id[:8]}", {}
    for side in ("mine", "theirs"):
        git(work, "checkout", "-q", "--detach", "main")
        for change in case[side]:
            change(work)
        git(work, "commit", "-qam", side)
        commits[side] = git(work, "rev-parse", "HEAD")
    git(work, "branch", branch, commits["mine"])
    git(work, "push", "-q", "origin", branch, f"{commits['theirs']}:refs/heads/main")
    git(work, "checkout", "-q", "main")
    return SimpleNamespace(work=work, branch=branch, head=commits["mine"], base=commits["theirs"])


async def tests_pass(tree: Path, only: str | None = None) -> bool:
    from life_graph.services.dev.verifiers import verifier_chain

    ctx = dict(SANDBOX)
    if only:
        ctx["sandbox_test_command"] = f"python -m pytest -q -p no:cacheprovider {only}"
    (r,) = await verifier_chain.run_chain(["tests_pass"], tree, ctx)
    return bool(r.passed and not r.inconclusive)


async def hidden(repo: SimpleNamespace, commit: str, text: str, base: Path) -> bool:
    """The hidden test and the project's own tests on *commit*."""
    tree = base / f"check_{uuid.uuid4().hex[:6]}"
    git(repo.work, "worktree", "add", "-q", "--detach", str(tree), commit)
    (tree / "tests" / "test_hidden_both.py").write_text(text)
    return await tests_pass(tree)


async def run_one(engine: str, name: str, project: Path) -> dict:
    from life_graph.drivers import dispatcher as disp
    from life_graph.drivers.base import ContextPacket
    from scripts.bench_drivers import make_driver

    case, task_id = CASES[name], str(uuid.uuid4())
    base = Path(
        tempfile.mkdtemp(prefix="lg_dispatch_clash_", dir=disp.tenant_scratch_root("bench"))
    )
    started = time.monotonic()
    filed: list = []
    try:
        repo = build(project, case, base, task_id)
        if engine == "qwen_code":
            from life_graph.drivers.qwen_code import QwenCodeDriver

            driver, model = QwenCodeDriver(), None
        else:
            driver, model = make_driver(engine)
        d = disp.TaskDispatcher(session_factory=lambda: None)

        async def nothing(*_a, **_k):
            return None

        async def prepare(run, **_k):
            run.packet = ContextPacket(
                task_id=uuid.UUID(task_id), tenant_id="bench", task_type="code_change",
                instruction=run.instruction, persona_model=model,
                persona_system_prompt="You are Code Fixer. Make the smallest correct change.",
                allowed_tools=["code_read", "code_search", "code_list", "code_edit", "file_write"],
                project_context={"path": str(repo.work), "base_branch": "main", **SANDBOX},
            )  # fmt: skip
            run.verify_chain = list(CHECKS)

        async def select(*_a, **_k):
            return driver

        async def file_approval(**kw):
            filed.append(kw)

        for step in ("_check_wip_limits", "_persist_checkpoint", "_apply_start_floor", "_emit",
                     "_budget_gate", "_log_outcome", "_emit_steps", "_book_spend", "_record_stats",
                     "_record_risk_report", "_record_verification", "_climb", "_end_transaction"):  # fmt: skip
            setattr(d, step, nothing)
        d._prepare_packet, d._select_driver, d._create_pr_approval = prepare, select, file_approval
        result = await d.conflict_dispatch(
            tenant_id="bench", task_id=task_id, instruction=case["task"], task_type="code_change",
            project_id=None, persona_name=None, session=None, timeout_seconds=300,
            request={"branch": repo.branch, "head": repo.head, "base_branch": "main",
                     "pr_url": "https://github.com/x/y/pull/1", "pr_number": "1", "round": 1,
                     "prior": {"result": {"output": case["said"]}}},
        )  # fmt: skip
        got = (result.metadata or {}).get("conflict") or {
            "outcome": "failed",
            "reason": result.error,
        }
        seconds = round(time.monotonic() - started, 1)
        right = None
        if filed:
            right = await hidden(
                repo, git(repo.work, "rev-parse", repo.branch), case["hidden"], base
            )
        elif git(repo.work, "rev-parse", repo.branch) != repo.head:
            right = False  # a refused fix must leave the branch alone
        return {"engine": engine, "case": name, "wanted": case["want"], "outcome": got["outcome"],
                "reason": got.get("reason"), "approval": bool(filed), "right": right,
                "seconds": seconds, "review": (result.metadata or {}).get("second_opinion_status"),
                "said": (result.output or "")[-1500:],
                "failures": (result.metadata or {}).get("verification_failures"),
                "diff": (filed[0]["continuation"]["diff"] if filed else None),
                "model": (result.metadata or {}).get("model") or model}  # fmt: skip
    except Exception as exc:  # noqa: BLE001 — one crash is one failed run
        return {"engine": engine, "case": name, "wanted": case["want"], "outcome": "crash",
                "reason": f"{type(exc).__name__}: {exc}"[:300], "approval": bool(filed),
                "right": None, "seconds": round(time.monotonic() - started, 1)}  # fmt: skip
    finally:
        shutil.rmtree(base, ignore_errors=True)


async def check_cases(project: Path) -> None:
    """Before any agent runs: each side passes its own tests, and only the clean case merges."""
    from life_graph.drivers.dispatcher import tenant_scratch_root

    async def one(name: str, case: dict) -> str:
        base = Path(tempfile.mkdtemp(prefix="lg_dispatch_clash_", dir=tenant_scratch_root("bench")))
        try:
            repo = build(project, case, base, str(uuid.uuid4()))
            out = [name]
            for side in ("head", "base"):
                tree = base / side
                git(repo.work, "worktree", "add", "-q", "--detach", str(tree), getattr(repo, side))
                out.append(f"{side} tests {'pass' if await tests_pass(tree) else 'FAIL'}")
                if case["hidden"]:
                    bad = await hidden(repo, getattr(repo, side), case["hidden"], base)
                    out.append("hidden " + ("PASSES ALREADY" if bad else "fails, as it should"))
            clash = subprocess.run(["git", "merge-tree", "--write-tree", "--name-only", repo.base,
                                    repo.head], cwd=repo.work, capture_output=True, text=True)  # fmt: skip
            out.append("clash" if clash.returncode else "no clash")
            return " | ".join(out)
        finally:
            shutil.rmtree(base, ignore_errors=True)

    for line in await asyncio.gather(*(one(n, c) for n, c in CASES.items())):
        print(line)


async def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--project", type=Path, required=True)
    p.add_argument("--engine", action="append", default=[])
    p.add_argument("--case", action="append", choices=list(CASES))
    p.add_argument("--repeat", type=int, default=1)
    p.add_argument("--jobs", type=int, default=1, help="runs at once (1 for a local model)")
    p.add_argument("--check-cases", action="store_true")
    p.add_argument("--out", type=Path)
    p.add_argument("-v", "--verbose", action="store_true")
    a = p.parse_args()
    if a.verbose:
        logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(message)s")
    if a.check_cases:
        await check_cases(a.project)
        return 0
    from life_graph.config import settings

    settings.driver_second_opinion_enabled = True
    # Its own runtime label, so a live worker's sweep leaves these containers alone.
    settings.edition = (settings.edition or "") + "-script"
    import life_graph.tools.code  # noqa: F401  registers the code_* tools
    from life_graph.services.dev import task_events

    task_events.emit = lambda *_a, **_k: None  # no database here
    gate = asyncio.Semaphore(a.jobs)

    async def bounded(engine: str, name: str) -> dict:
        async with gate:
            row = await run_one(engine, name, a.project)
        print(f"{row['engine']:<12.12} {row['case']:<36} {row['outcome']:<8} right={row['right']} "
              f"{row['seconds']}s {row['reason'] or ''}", flush=True)  # fmt: skip
        return row

    rows = await asyncio.gather(
        *(bounded(e, c) for e in a.engine for _ in range(a.repeat) for c in (a.case or CASES))
    )
    out = a.out or OUT_DIR / f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"start": START, "rows": rows}, indent=1))
    wrong = [r for r in rows if r["approval"] and not r["right"]]
    asked = [r for r in rows if r["wanted"] == "fixed" and r["case"] != "no-clash-after-all"]
    fixed = sum(r["outcome"] == "fixed" and bool(r["right"]) for r in asked)
    print(f"\nwrong results that reached an approval: {len(wrong)}\nagent clashes fixed: "
          f"{fixed}/{len(asked)}\n{out}")  # fmt: skip
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
