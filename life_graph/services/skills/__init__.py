"""Agent skills: catalog, intake, mounting and the paired benchmark.

race-app docs/research/2026-12-02-skills-management/04-decision.md:

- ``scan``     -- manifest, digest, SKILL.md frontmatter, the intake safety scan (pure);
- ``fetch``    -- read a skill folder from a repo at a pinned sha (git plumbing only);
- ``catalog``  -- intake, acknowledgement, edits, updates and drift, status changes;
- ``mount``    -- which skills a run gets, staged read-only for the claude_code sandbox;
- ``bench_suite`` -- the fixed suite of race-app UI tasks;
- ``graders``  -- the check:contrast / check:label-in-name verifiers;
- ``bench``    -- scheduling under the caps, grading, admission test, decision rule.

Nothing here ever runs a file that came with a skill.
"""
