# Sandbox image for the claude_code driver (life_graph/drivers/claude_code.py).
#
# The driver used to run `claude -p ...` as a plain host subprocess: scoped
# by --allowedTools/--permission-mode, but with no OS-level boundary behind
# that scoping. This image is that boundary — the CLI runs here instead,
# writable only inside the mounted worktree, with everything else from the
# host (other projects, .env, credentials besides its own token) absent.
#
# The `claude` binary is NOT vendored in git (it's a ~200MB signed release
# artifact under Anthropic's own license) — build.sh copies it in from a
# working local install at build time.
#
# Build: docker/claude-driver/build.sh
FROM ghcr.io/astral-sh/uv:0.12.14 AS uv
# Bun for projects on `sandbox_toolchain: bun`: the same pinned binary as
# docker/verifier-node (a unit test keeps the pins equal), so the agent runs
# its project's tests with the runtime the verifiers use.
FROM oven/bun:1.4.5@sha256:3aa040e5445efa09d75bb428a64ba50db13e2b3ac9b6b0c7f145615f62b2ee18 AS bun
# `ui-check` (life_graph/services/dev/ui_check/cli.py): the browser, Node and the
# check's two npm packages, from the same Playwright image and pins as
# docker/verifier-ui (a unit test keeps them equal), so the agent's in-run
# findings are measured by the same Chromium as the ui_geometry verifier.
# Only the headless shell is taken (the check runs headless).
FROM mcr.microsoft.com/playwright:v1.63.0-noble@sha256:eff16c30e6f3f4af0a03fa4b706120d5e9b0891c344a27d64559aff5900a4a27 AS playwright
WORKDIR /opt/ui-check
RUN npm init -y >/dev/null \
    && npm install --no-audit --no-fund --omit=dev playwright-core@1.63.0 axe-core@4.14.1

FROM python:3.12-slim
# git: the CLI's own Bash tool uses it for context (git diff/log), not for
# committing — landing commits happen on the host afterward, via hardened git.
# curl: project test suites call it (race-app's do; 2026-11-28).
RUN apt-get update \
    && apt-get install -y --no-install-recommends git ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*
# The verifier image's toolchain, same pins (docker/verifier/Dockerfile; a unit
# test keeps them equal). The project's cached verifier venv is mounted
# read-only at /venv with --system-site-packages, so these are the pytest/ruff
# /mypy it falls back to, exactly as in the verifiers. Installed at build time:
# the runtime's egress allowlist reaches no package index.
COPY --from=uv /uv /usr/local/bin/uv
RUN pip install --no-cache-dir "pytest==9.1.1" "ruff==0.16.1" "mypy==1.15.0"
COPY --from=bun /usr/local/bin/bun /usr/local/bin/bun
RUN ln -s /usr/local/bin/bun /usr/local/bin/bunx && bun --version
COPY --from=playwright /usr/bin/node /usr/local/bin/node
COPY --from=playwright /opt/ui-check /opt/ui-check
COPY --from=playwright /ms-playwright/chromium_headless_shell-1243 /ms-playwright/chromium_headless_shell-1243
# Chromium's system libraries (Playwright's own list for this distribution).
RUN /usr/local/bin/node /opt/ui-check/node_modules/playwright-core/cli.js install-deps chromium-headless-shell \
    && rm -rf /var/lib/apt/lists/* \
    && NODE_PATH=/opt/ui-check/node_modules /usr/local/bin/node -e "require('playwright-core'); require('axe-core'); console.log('ui-check deps ok')"
ENV PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
# The command itself: its scripts and the project's recipe are mounted at /lg-ui-check
# for UI tasks only (drivers/claude_code.py); anywhere else it says it is not available.
COPY ui-check /usr/local/bin/ui-check
RUN chmod 755 /usr/local/bin/ui-check
COPY claude-bin /usr/local/bin/claude
RUN chmod +x /usr/local/bin/claude
# Never run as root; the sandbox also passes --user explicitly.
USER 65534:65534
WORKDIR /work
