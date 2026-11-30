# Sandbox image for the codex driver's task runtime (life_graph/drivers/codex.py,
# driver_codex_sandbox="task").
#
# On the host, Codex's own sandbox confines writes and network but not reads:
# an unattended agent there could read every file this user can and send it
# to the model. This image is the outer boundary instead, the same one the
# claude_code driver runs in (docker/claude-driver): the worktree is the only
# writable host path besides the account's dedicated CODEX_HOME, the network
# is a per-task internal bridge whose only way out is the egress proxy, and
# nothing of the host (other projects, .env, ~/.codex) is present.
#
# The `codex` binary is NOT vendored in git (a ~300MB release artifact) --
# build.sh copies the static musl binary of the machine's own install in at
# build time, together with the code-mode host it spawns from beside itself
# and the `rg` it ships for its file search.
#
# Build: docker/codex-driver/build.sh [image:tag]
FROM ghcr.io/astral-sh/uv:0.12.14 AS uv
# Bun for projects on `sandbox_toolchain: bun`: the same pinned binary as
# docker/verifier-node and docker/claude-driver (a unit test keeps them equal).
FROM oven/bun:1.4.5@sha256:3aa040e5445efa09d75bb428a64ba50db13e2b3ac9b6b0c7f145615f62b2ee18 AS bun

FROM python:3.12-slim
# git: Codex reads git context (status/diff/log) and refuses a non-git
# directory; commits happen on the host afterwards. curl: project test suites
# call it (race-app's do), as in the claude image.
RUN apt-get update \
    && apt-get install -y --no-install-recommends git ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*
# The verifier image's toolchain, same pins (docker/verifier/Dockerfile; a unit
# test keeps them equal). Installed at build time: the runtime's egress
# allowlist reaches no package index.
COPY --from=uv /uv /usr/local/bin/uv
RUN pip install --no-cache-dir "pytest==9.1.1" "ruff==0.16.1" "mypy==1.15.0"
COPY --from=bun /usr/local/bin/bun /usr/local/bin/bun
RUN ln -s /usr/local/bin/bun /usr/local/bin/bunx && bun --version
COPY codex-bin /usr/local/bin/codex
COPY codex-code-mode-host-bin /usr/local/bin/codex-code-mode-host
COPY rg-bin /usr/local/bin/rg
RUN chmod 0755 /usr/local/bin/codex /usr/local/bin/codex-code-mode-host /usr/local/bin/rg \
    && codex --version
# Never run as root; the runtime also passes --user explicitly.
USER 65534:65534
WORKDIR /work
