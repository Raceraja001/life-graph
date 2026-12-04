# __APP_NAME__ — Code Standards

Every change to this repository follows these standards. Agents read this file before they work and
reviewers check changes against it. The automatic quality gates (complexity, duplication, size, security
patterns, secrets, dependencies, architecture rules) enforce part of it; the rest is up to the author and
the reviewer. Change a standard only on purpose, in its own commit.

## Naming

- Names say what a thing is or does, in the project's domain words. No abbreviations a newcomer would not
  know; no `data`, `info`, `helper`, `manager`, `utils` as a whole name.
- Functions are verbs (`load_settings`, `sendInvite`); booleans read as questions (`is_ready`, `hasAccess`).
- Follow the language's convention: `snake_case` functions and files in Python, `camelCase` functions and
  `PascalCase` components/types in TypeScript, `UPPER_CASE` constants.
- One name per concept across the codebase: if it is a `project` in the API, it is not a `repo` in the UI.

## Structure

- One module, component or hook has one responsibility. Split a file before it reaches its size limit
  (default: 400 lines for `.ts`/`.tsx`, 800 for `.py`); split a function before it passes 100 lines or a
  cyclomatic complexity of 15.
- Keep layers apart: UI does not talk to the database, domain logic does not import UI, and code goes in
  the folder its layer and feature say. Architecture rules, when the project has them, are enforced.
- Reuse before writing: search for an existing helper first; extract shared code instead of copying it.
- Pure logic lives in small functions with unit tests; I/O (network, disk, database) stays at the edges.
- No dead code: delete unused functions, flags and branches instead of commenting them out.

## Error handling

- Fail loudly and early: validate input at the boundary, and raise or return a typed error with a message
  that names what was wrong and what to do.
- Never swallow an exception silently. Catch only what you can handle; when you deliberately continue,
  log why (and say so in a comment).
- A check that could not run is "not checked", never "passed".
- User-facing errors are plain sentences without stack traces or secrets.

## Logging

- Use the project's logger, never `print`/`console.log` in application code.
- Levels: `debug` for detail, `info` for state changes, `warning` for a recoverable problem, `error` for a
  failure someone must act on.
- Log the identifiers needed to trace a problem (task, request, project), never secrets, tokens, passwords
  or personal data.

## Tests

- Every change to behaviour comes with a test that fails without it. Bug fixes start with the failing test.
- Tests are fast, isolated and deterministic: no real network, no sleeps, no order dependence.
- Test behaviour through the public interface, not private details. One concept per test, named after the
  behaviour it checks.
- Never weaken, skip or delete a test to make a change pass; fix the code, or explain why the test is wrong.

## Comments and documentation

- Comments explain *why* (a constraint, a decision, an incident), not *what* the code already says.
- Public functions, classes and modules get a short docstring or JSDoc: what it does, inputs, errors.
- Keep comments true: update or delete them with the code they describe.
- Record decisions and their reasons in the docs or the commit message, not in chat.

## Security

- Secrets come from the environment or a secret store, never from source, logs or test fixtures.
- Build SQL with bound parameters, shell commands with argv lists, HTML with escaping.
- New dependencies: a maintained package under an allowed licence, at a pinned version without known
  vulnerabilities.

## Commits

- Small, focused commits with an imperative subject under 72 characters (`Add retry to the sync job`),
  optionally a conventional prefix (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`).
- The body says why the change was needed and anything a reviewer must know.
- Each commit builds and passes the tests; never commit generated files, secrets or local settings.
