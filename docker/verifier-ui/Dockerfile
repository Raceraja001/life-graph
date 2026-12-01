# UI sandbox image for the ui_geometry verifier (life_graph/services/dev/ui_geometry.py).
#
# Same contract as docker/verifier-node: the check runs read-only, with no
# network (--network none). The project's own dev server starts inside the
# same container and the browser reaches it over the container's loopback,
# so the only thing the page can talk to is the project itself.
#
# Base: Playwright's image (Apache-2.0), which carries Chromium and its system
# libraries. playwright-core drives it; axe-core (MPL-2.0) is installed as an
# unmodified npm dependency and injected into the page as-is. Bun is copied in
# with the same pin as docker/verifier-node, for projects on the bun toolchain.
# The check script itself is not baked in: the verifier mounts it read-only
# from life_graph/services/dev/ui_check/, so a script change needs no rebuild.
#
# Build:  docker build --label life-graph.keep=true -t life-graph-verifier:ui-<sha> docker/verifier-ui
FROM oven/bun:1.4.5@sha256:3aa040e5445efa09d75bb428a64ba50db13e2b3ac9b6b0c7f145615f62b2ee18 AS bun

FROM mcr.microsoft.com/playwright:v1.63.0-noble@sha256:eff16c30e6f3f4af0a03fa4b706120d5e9b0891c344a27d64559aff5900a4a27
COPY --from=bun /usr/local/bin/bun /usr/local/bin/bun
RUN ln -s /usr/local/bin/bun /usr/local/bin/bunx && bun --version
WORKDIR /opt/ui-check
RUN npm init -y >/dev/null \
    && npm install --no-audit --no-fund --omit=dev playwright-core@1.63.0 axe-core@4.14.1 \
    && node -e "require('playwright-core'); require('axe-core'); console.log('ui-check deps ok')"
ENV NODE_PATH=/opt/ui-check/node_modules \
    PLAYWRIGHT_BROWSERS_PATH=/ms-playwright
# Never run as root; the sandbox also passes --user explicitly.
USER 65534:65534
WORKDIR /work
