"""Does a started version work? Its health path answers, and its page really shows something.

A single-page app answers 200 even when its script crashes, so an HTML page is also opened
in a browser (the UI verifier image) on the product's own network.
"""

from __future__ import annotations

import asyncio

from life_graph.config import settings
from life_graph.services.dev.deploy import host, router

_RENDER = """
const { chromium } = require('playwright-core');
(async () => {
  const b = await chromium.launch({ args: ['--no-sandbox', '--disable-dev-shm-usage'] });
  const p = await b.newPage({ viewport: { width: 390, height: 844 } });
  const errors = [];
  p.on('pageerror', (e) => errors.push(String(e.message).slice(0, 200)));
  const r = await p.goto(process.argv[1], { waitUntil: 'load', timeout: 30000 });
  if (!/html/.test(r.headers()['content-type'] || '')) return b.close();
  const shown = () => p.evaluate(() =>
    document.body.innerText.trim().length > 0 || !!document.querySelector('canvas,img,svg'));
  for (let i = 0; i < 20 && !(await shown()) && !errors.length; i++) await p.waitForTimeout(500);
  await p.waitForTimeout(500);
  const ok = await shown();
  await b.close();
  if (errors.length) { console.error('PAGE the page crashed: ' + errors[0]); process.exit(1); }
  if (!ok) { console.error('PAGE the page stays blank'); process.exit(1); }
})().catch((e) => { console.error(String(e).slice(0, 300)); process.exit(2); });
"""


async def _logs(container: str, secrets: dict[str, str]) -> str:
    _, text = await host.run(["docker", "logs", "--tail", "15", container])
    return host.redact(text, secrets).strip()[-400:]


async def check(
    container: str, network: str, path: str, secrets: dict[str, str] | None = None
) -> None:
    """Wait until *container* works. Raises :class:`host.DeployError` saying what is wrong."""
    loop = asyncio.get_running_loop()
    deadline = loop.time() + settings.product_deploy_health_timeout
    good = 0
    while good < 3:
        good = good + 1 if await router.fetch_ok(container, path) else 0
        if good == 0 and loop.time() > deadline:
            logs = await _logs(container, secrets or {})
            raise host.DeployError(
                f"{path} did not answer within {settings.product_deploy_health_timeout}s"
                + (f". Last output: {logs}" if logs else "")
            )
        await asyncio.sleep(1)
    name = f"{container}-page"
    code, text = await host.run(
        ["docker", "run", "--rm", "--name", name, "--network", network, "--cap-drop", "ALL",
         "--security-opt", "no-new-privileges", "--pids-limit", "512", "--memory", "1g",
         "--cpus", "2", "--label", f"{host.LABEL}=1", "-e", "HOME=/tmp", "--entrypoint", "node",
         settings.verifier_sandbox_ui_image, "-e", _RENDER,
         f"http://{container}:{host.APP_PORT}{path if path.endswith('/') else '/'}"],
        timeout=90,
    )  # fmt: skip
    if code != 0:
        await host.remove_container(name)
        _, mark, why = text.partition("PAGE ")
        raise host.DeployError(
            why[:300] if mark else f"the page could not be opened: {text[-300:]}"
        )
