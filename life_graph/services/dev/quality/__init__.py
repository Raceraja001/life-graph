"""Code-quality gates, trends and the weekly audit (race-app
docs/specs/PRODUCT_AUTOMATION_PLAN.md, "Quality layers" 1, 3 and 4).

* **Layer 1** (:mod:`.gates`): verifier-chain checks that judge only what a
  change introduces -- security patterns (Semgrep, our own rules), complexity,
  duplication, function/file size and architecture rules -- plus the gitleaks
  and osv-scanner layers of the existing ``no_secrets_in_diff`` and
  ``no_vulnerable_deps_in_diff``. Every tool is an unmodified upstream release
  in ``docker/verifier-quality``, run through :mod:`.runner`.
* **Layer 3** (:mod:`.trends`): a nightly whole-repo snapshot per project,
  stored in ``quality_snapshots``; a worse metric becomes a morning-report line.
* **Layer 4** (:mod:`.audit`): a weekly claude_code audit of a random sample
  of the week's merged code, stored in ``quality_audits``; its top findings
  become normal tasks through the duplicate guard.

Per-project settings come from the registry's ``quality_gates`` (:mod:`.config`),
never from the worktree.
"""
