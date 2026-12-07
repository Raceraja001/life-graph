"""Previews, production releases and rollback for products made with race-app.

- ``contract``: how a repo says it is built, started and checked (``deploy.json``, or
  nothing for a Vite app);
- ``host``: the docker commands: images, isolated networks, containers, data copies;
- ``router``: the one Caddy container that owns the ports and switches traffic;
- ``build``: a commit to an image, inside the verifier sandbox;
- ``flow``: rows, the ``product_release`` approval, and the owner's actions;
- ``rollout``: running a version: previews, go-live, data safety, recovery;
- ``watch``: the dev-task runner's loop over branches and waiting rows;
- ``health``: alerts for a failed release and a live product that is down.

Operations: docs/OPERATIONS.md, "Product deploys".
"""
