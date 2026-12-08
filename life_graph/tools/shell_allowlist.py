"""Allowlisted shell for ``run_command`` (``tool_shell_mode=allowlist``).

``run_command`` used to offer two choices: off, or an arbitrary shell string
behind a denylist that its own module calls "a mistake-catcher, NOT a security
boundary". The ops personas therefore stayed off, since a model holding a
full shell is a model holding the machine.

This mode is a boundary of its own:

- **No shell.** The command is split with ``shlex`` and run with exec, so
  ``;``, ``|``, ``&&``, redirection, ``$()`` and globbing do not exist. A
  command containing any shell metacharacter is refused outright, rather than
  silently run without it.
- **Allowlisted programs only**, by bare name (no paths, so ``./evil`` or
  ``/tmp/ls`` cannot stand in for one), each with the subcommands or flags that
  keep it read-only: ``docker ps`` but not ``docker rm``, ``git log`` but not
  ``git push``, and ``find`` without ``-exec`` or ``-delete``.
- **File arguments stay in the roots.** For programs that read files, every
  argument that names a path must resolve inside ``tool_fs_roots`` and must not
  be credential material (the same check the file tools use). ``grep`` skips
  credential files inside a folder too, and ``git diff`` compares only within
  the repository it runs in.
- **No secrets in the child.** The child gets PATH, HOME and the locale only,
  never the API's environment, which holds its keys.

The result is enough to answer "is the disk full, is the container up, what
did the last deploy log say" and nothing that changes the machine.
"""

from __future__ import annotations

import os
import shlex
from typing import TYPE_CHECKING

from life_graph.tools._guards import (
    _SENSITIVE_DIR_NAMES,
    _SENSITIVE_FILE_NAMES,
    _SENSITIVE_SUFFIXES,
    ToolDeniedError,
    resolve_in_roots,
)

if TYPE_CHECKING:
    from collections.abc import Callable
    from pathlib import Path

_METACHARS = set(";&|<>`$\n\r")

# Programs that read files: path-like arguments are confined.
_READERS = {"ls", "cat", "head", "tail", "wc", "grep", "stat", "file", "tree", "find", "du"}
# Programs that only report state; arguments are flags.
_REPORTERS = {
    "df",
    "free",
    "uptime",
    "uname",
    "whoami",
    "hostname",
    "date",
    "nproc",
    "lscpu",
    "lsblk",
}

_FIND_DENY = {
    "-exec",
    "-execdir",
    "-ok",
    "-okdir",
    "-delete",
    "-fprint",
    "-fprint0",
    "-fprintf",
    "-fls",
}
_DOCKER_SUB = {"ps", "images", "logs", "stats", "info", "version", "top", "df"}
_DOCKER_COMPOSE_SUB = {"ps", "logs", "ls", "top", "images"}
_GIT_SUB = {
    "status",
    "log",
    "diff",
    "show",
    "rev-parse",
    "describe",
    "ls-files",
    "shortlog",
    "blame",
}
_SYSTEMCTL_SUB = {"status", "is-active", "is-enabled", "is-failed", "list-units", "list-timers"}
_JOURNAL_DENY_PREFIX = ("--vacuum", "--rotate", "--flush", "--relinquish", "--sync", "--setup-keys")
_PS_ARGS = {"aux", "-ef", "-e", "-A", "-o", "-eo", "--forest", "-u", "-p"}


def _deny(why: str) -> ToolDeniedError:
    return ToolDeniedError(f"Command not allowed in allowlist mode: {why}.")


def _check_paths(args: list[str], cwd: Path) -> None:
    for arg in args:
        value = arg.split("=", 1)[1] if arg.startswith("-") and "=" in arg else arg
        if arg.startswith("-") and value is arg:
            if "/" in arg:
                raise _deny("a path joined to a flag; write it as its own argument")
            continue  # a plain flag
        looks_like_path = "/" in value or value.startswith("~") or (cwd / value).exists()
        if looks_like_path:
            target = value if value.startswith(("/", "~")) else str(cwd / value)
            resolve_in_roots(target, tool_name="run_command")


def _docker(args: list[str]) -> None:
    if not args:
        raise _deny("docker needs a subcommand")
    if args[0] == "compose":
        if len(args) < 2 or args[1] not in _DOCKER_COMPOSE_SUB:
            raise _deny(f"docker compose allows only {', '.join(sorted(_DOCKER_COMPOSE_SUB))}")
        if args[1] == "logs" and not any(
            a in ("--tail", "-n") or a.startswith("--tail=") for a in args
        ):
            raise _deny("docker compose logs needs --tail N")
        return
    if args[0] not in _DOCKER_SUB:
        raise _deny(f"docker allows only {', '.join(sorted(_DOCKER_SUB))}")
    if args[0] == "stats" and "--no-stream" not in args:
        raise _deny("docker stats needs --no-stream")
    if args[0] == "logs" and ("-f" in args or "--follow" in args):
        raise _deny("docker logs cannot follow")


def _git(args: list[str]) -> None:
    # The subcommand comes first: global options (-c, -C, --exec-path) can
    # run programs or point git elsewhere.
    if not args or args[0] not in _GIT_SUB:
        raise _deny(f"git allows only {', '.join(sorted(_GIT_SUB))}, with no options before it")
    if any(a.startswith("--output") or a.startswith("--ext-diff") for a in args):
        raise _deny("git output redirection is not allowed")


def _git_diff(args: list[str], cwd: Path) -> None:
    """Keep ``git diff`` inside one repository.

    Given a path outside the repository (or run outside one) git compares any
    two files or folders on disk, whatever they hold.
    """
    top = next((d for d in (cwd, *cwd.parents) if (d / ".git").exists()), None)
    if top is None:
        raise _deny("git diff needs a working directory inside a repository")
    for arg in args:
        if arg.startswith("--no-i"):  # --no-index, or a shortened form of it
            raise _deny("git diff compares only within a repository")
        if arg.startswith("-"):
            continue
        target = (cwd / os.path.expanduser(arg)).resolve()
        if target != top and top not in target.parents:
            raise _deny("git diff paths must be inside the repository")


# grep's long options that neither follow links nor read other files.
_GREP_LONG = frozenset(
    {
        "--",
        "--after-context",
        "--basic-regexp",
        "--before-context",
        "--color",
        "--context",
        "--count",
        "--exclude",
        "--exclude-dir",
        "--extended-regexp",
        "--files-with-matches",
        "--files-without-match",
        "--fixed-strings",
        "--ignore-case",
        "--include",
        "--invert-match",
        "--line-number",
        "--line-regexp",
        "--max-count",
        "--no-filename",
        "--no-messages",
        "--only-matching",
        "--perl-regexp",
        "--quiet",
        "--recursive",
        "--regexp",
        "--text",
        "--with-filename",
        "--word-regexp",
    }
)


def _any_case(name: str) -> str:
    """*name* as a glob matching any case: on /mnt/h ``.ENV`` is ``.env``."""
    return "".join(f"[{c.lower()}{c.upper()}]" if c.isalpha() else c for c in name)


_GREP_SKIP = (
    f"--exclude={_any_case('.env')}*",
    *(f"--exclude={_any_case(n)}" for n in sorted(_SENSITIVE_FILE_NAMES)),
    *(f"--exclude=*{_any_case(n)}" for n in sorted(_SENSITIVE_SUFFIXES)),
    *(f"--exclude-dir={_any_case(n.rsplit('/')[-1])}" for n in sorted(_SENSITIVE_DIR_NAMES)),
)


def _grep(args: list[str]) -> list[str]:
    """grep's arguments with credential files skipped, or a refusal.

    A folder passes the path check, and a recursive grep then opens every file
    below it. grep obeys the last matching include/exclude, so the caller's
    come first and ours after them, ahead of every other argument.
    """
    for a in args:
        if a.startswith("--"):
            name, sep, _ = a.partition("=")
            if name not in _GREP_LONG or (name in ("--include", "--exclude") and not sep):
                raise _deny(f"grep option {name}")
        elif a.startswith("-") and (set(a) & set("RfdD")):
            raise _deny("grep -R, -f, -d and -D (use -r, and -e for a pattern)")
    filters = [a for a in args if a.startswith(("--include=", "--exclude="))]
    return [*filters, *_GREP_SKIP, *(a for a in args if a not in filters)]


def _systemctl(args: list[str]) -> None:
    if any(
        a.startswith(("--ho", "--ma")) or (a[:2] != "--" and a[:1] == "-" and set(a) & set("HM"))
        for a in args
    ):
        raise _deny("systemctl answers for this machine only")
    sub = next((a for a in args if not a.startswith("-")), "list-units")
    if sub not in _SYSTEMCTL_SUB:
        raise _deny(f"systemctl allows only {', '.join(sorted(_SYSTEMCTL_SUB))}")


def _journalctl(args: list[str]) -> None:
    if any(a.startswith(_JOURNAL_DENY_PREFIX) for a in args):
        raise _deny("journalctl maintenance flags are not allowed")
    if "-f" in args or "--follow" in args:
        raise _deny("journalctl cannot follow")


def _ps(args: list[str]) -> None:
    # BSD-style options ("e", "eww") print every process's environment, which
    # holds secrets, so the only BSD form accepted is "aux".
    takes_value = {"-o", "-eo", "-p", "-u"}
    i = 0
    while i < len(args):
        a = args[i]
        if a in takes_value:
            if i + 1 < len(args) and "environ" in args[i + 1]:
                raise _deny("ps cannot show process environments")
            i += 2
            continue
        if a.startswith("--sort=") or a in _PS_ARGS:
            i += 1
            continue
        raise _deny(f"ps argument {a!r} (use aux, -ef, -eo FORMAT, -p PID, --sort=KEY)")


def _ss(args: list[str]) -> None:
    # -K kills sockets; -D writes a file and -F reads one.
    for a in args:
        long = a.partition("=")[0]
        if a.startswith("--"):
            if any(o.startswith(long) for o in ("--kill", "--diag", "--filter")):
                raise _deny("ss cannot kill sockets or use files")
        elif a.startswith("-") and set(a) & set("KDF"):
            raise _deny("ss cannot kill sockets or use files")


def _date(args: list[str]) -> None:
    # Only printing the time: -f and -r read files, -s sets the clock.
    if any(
        not a.startswith("+") and a not in ("-u", "--utc", "-R", "-I", "-Iseconds") for a in args
    ):
        raise _deny("date takes only -u, -R, -I and a +FORMAT")


def _hostname(args: list[str]) -> None:
    if any(a not in ("-f", "-s", "-d", "-i", "-I") for a in args):
        raise _deny("hostname takes only -f, -s, -d, -i and -I")


def _tree(args: list[str]) -> None:
    # -o writes the listing to a file; -R can write one per folder.
    if any(
        a.startswith("--output") or (a[:1] == "-" and a[:2] != "--" and set(a) & set("oR"))
        for a in args
    ):
        raise _deny("tree cannot write files")


_SPECIAL: dict[str, Callable[[list[str]], None]] = {
    "docker": _docker,
    "git": _git,
    "systemctl": _systemctl,
    "journalctl": _journalctl,
    "ps": _ps,
    "ss": _ss,
    "date": _date,
    "hostname": _hostname,
    "tree": _tree,
}

ALLOWED_PROGRAMS = frozenset(_READERS | _REPORTERS | set(_SPECIAL))


def parse(command: str, cwd: Path) -> list[str]:
    """argv for ``command`` if it is allowed, else :class:`ToolDeniedError`."""
    if any(c in _METACHARS for c in command):
        raise _deny("shell operators (; | & < > $ `) are not available; run one program")
    try:
        argv = shlex.split(command)
    except ValueError as exc:
        raise _deny(f"could not parse ({exc})") from exc
    if not argv:
        raise _deny("empty command")
    program, args = argv[0], argv[1:]
    if "/" in program or program not in ALLOWED_PROGRAMS:
        raise _deny(f"{program!r} is not on the allowlist ({', '.join(sorted(ALLOWED_PROGRAMS))})")
    if program in _SPECIAL:
        _SPECIAL[program](args)
    if program == "find" and _FIND_DENY & set(args):
        raise _deny("find cannot run or delete")
    if program in _READERS or program == "git":
        _check_paths(args if program != "grep" else _grep_paths(args), cwd)
    if program == "git" and args[0] == "diff":
        _git_diff(args[1:], cwd)
    if program == "grep":
        return [program, *_grep(args)]
    return argv


def _grep_paths(args: list[str]) -> list[str]:
    """grep's first operand is the pattern unless -e supplied one (-f is refused)."""
    operands = [a for a in args if not a.startswith("-")]
    # "-ne" and "-eTEXT" supply the pattern as much as "-e" does.
    has_pattern_flag = any(
        a.startswith("--regexp") if a.startswith("--") else a.startswith("-") and "e" in a
        for a in args
    )
    flags = [a for a in args if a.startswith("-")]
    files = operands if has_pattern_flag else operands[1:]
    return flags + files


def child_env() -> dict[str, str]:
    """The child's whole environment: no API keys, no tokens."""
    keep = ("PATH", "HOME", "LANG", "LC_ALL", "TZ")
    env = {k: os.environ[k] for k in keep if k in os.environ}
    env.setdefault("PATH", "/usr/local/bin:/usr/bin:/bin")
    return env
