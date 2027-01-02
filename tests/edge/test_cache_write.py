"""Exercise the Worker's cold paths with the Fetch API and a failing Cache API."""

import shutil
import subprocess
from pathlib import Path

import pytest


@pytest.mark.parametrize("path", ["/healthz", "/rooms"])
def test_failed_cache_write_does_not_repeat_the_origin_request(tmp_path, path):
    node = shutil.which("node")
    if node is None:
        pytest.skip("needs Node for the Fetch API")
    source = Path(__file__).resolve().parents[2] / "edge" / "src" / "worker.js"
    worker = source.read_text(encoding="utf-8").replace(
        'import ROUTING from "./routing.json";',
        'const ROUTING = {edge_cached: {"/healthz": 10}, edge_revalidate: {"/rooms": 5}, '
        'edge_key: {"/rooms": {}}};',
    )
    (tmp_path / "worker.mjs").write_text(worker, encoding="utf-8")
    probe = """
        import worker from './worker.mjs';
        import assert from 'node:assert/strict';
        globalThis.caches = {default: {
            async match() {},
            async put() { writes++; throw new Error('cache unavailable'); },
        }};
        let calls = 0, writes = 0;
        globalThis.fetch = async () => new Response(`answer ${++calls}`);
        const request = new Request('https://example.org' + process.argv[1]);
        const reply = await worker.fetch(request, {}, {});
        assert.equal(writes, 1);
        assert.equal(calls, 1);
        assert.equal(await reply.text(), 'answer 1');
    """
    subprocess.run([node, "--input-type=module", "-e", probe, path], cwd=tmp_path, check=True)
