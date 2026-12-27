import os
import subprocess
from pathlib import Path


def test_demo_isolates_room_budget():
    run = subprocess.run(
        ["bash", "examples/beautiful_chat.sh"],
        cwd=Path(__file__).resolve().parents[1],
        env={**os.environ, "CHAT_RATE_ROOMS_PER_DAY": "2"},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=90,
    )
    assert run.returncode == 0 and "== done" in run.stdout, run.stdout
