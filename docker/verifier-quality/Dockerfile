# Quality-gate image for the verifier chain (life_graph/services/dev/quality/).
#
# Layer 1 of race-app docs/specs/PRODUCT_AUTOMATION_PLAN.md: security patterns,
# secrets, vulnerable dependencies and licences, complexity, duplication, size
# and architecture rules. Every tool is an unmodified upstream release at a
# pinned version (licences: race-app docs/research/2026-12-04-code-quality-layers.md):
#
#   semgrep 1.186.0            LGPL-2.1+ engine, run as a separate program; the
#                              rules are our own (rules/semgrep/), never the
#                              registry's (Semgrep Rules License, not open source)
#   lizard 1.26.1              MIT   complexity and function length
#   import-linter 2.17         BSD-2 Python architecture contracts
#   gitleaks 8.30.1            MIT   secrets
#   osv-scanner 2.7.1          Apache-2.0 vulnerable dependencies and licences
#   jscpd 5.4.3                MIT   duplication
#   dependency-cruiser 18.9.0  MIT   JS/TS architecture rules
#   typescript 5.9.3           Apache-2.0 (dependency-cruiser parses .ts/.tsx with it)
#
# Same contract as docker/verifier: checks run read-only, as a non-root user;
# only osv-scanner's scan gets a network (it queries osv.dev and deps.dev with
# the lockfiles' package names; nothing from the worktree runs).
#
# Build:  docker build --label life-graph.keep=true -t life-graph-verifier:quality-<sha> docker/verifier-quality
FROM node:22-slim AS node
RUN mkdir -p /opt/quality-node \
    && cd /opt/quality-node \
    && npm init -y >/dev/null \
    && npm install --no-audit --no-fund --ignore-scripts "jscpd@5.4.3" "dependency-cruiser@18.9.0" \
        "typescript@5.9.3" \
    && /opt/quality-node/node_modules/.bin/jscpd --version \
    && /opt/quality-node/node_modules/.bin/depcruise --version

FROM python:3.12-slim
ARG GITLEAKS_SHA256=551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb
ARG OSV_SHA256=fb7dab19a8bd9bbe5c3189f09d4b7ee1820c9553a23bac202648a56efd2f6ee8
RUN apt-get update \
    && apt-get install -y --no-install-recommends git ca-certificates curl \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir "semgrep==1.186.0" "lizard==1.26.1" "import-linter==2.17"
RUN curl -fsSL -o /tmp/gitleaks.tgz \
        https://github.com/gitleaks/gitleaks/releases/download/v8.30.1/gitleaks_8.30.1_linux_x64.tar.gz \
    && echo "${GITLEAKS_SHA256}  /tmp/gitleaks.tgz" | sha256sum -c - \
    && tar -xzf /tmp/gitleaks.tgz -C /usr/local/bin gitleaks \
    && rm /tmp/gitleaks.tgz \
    && curl -fsSL -o /usr/local/bin/osv-scanner \
        https://github.com/google/osv-scanner/releases/download/v2.7.1/osv-scanner_linux_amd64 \
    && echo "${OSV_SHA256}  /usr/local/bin/osv-scanner" | sha256sum -c - \
    && chmod 755 /usr/local/bin/osv-scanner /usr/local/bin/gitleaks
COPY --from=node /usr/local/bin/node /usr/local/bin/node
COPY --from=node /opt/quality-node /opt/quality-node
RUN ln -s /opt/quality-node/node_modules/.bin/jscpd /usr/local/bin/jscpd \
    && ln -s /opt/quality-node/node_modules/.bin/depcruise /usr/local/bin/depcruise \
    && semgrep --version && lizard --version && gitleaks version && osv-scanner --version \
    && jscpd --version && depcruise --version && lint-imports --help >/dev/null
# semgrep writes its settings and logs under $HOME (/tmp in the sandbox).
ENV SEMGREP_SEND_METRICS=off SEMGREP_ENABLE_VERSION_CHECK=0
USER 65534:65534
WORKDIR /work
