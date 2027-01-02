"""Piping a UTF-8 note must give the same result as passing its path."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

SIGNER = Path(__file__).resolve().parents[2] / "scripts" / "sign.py"


@pytest.mark.parametrize("command", ["check", "e2e-key"])
def test_piped_note_uses_utf8_like_a_file(command, tmp_path):
    cli = [sys.executable, str(SIGNER)]
    root = subprocess.check_output([*cli, "did", "--seed", "demo"], text=True).strip()
    agent = subprocess.check_output([*cli, "did", "--seed", "agent"], text=True).strip()
    args = (
        ["delegate", agent, "*", "1"]
        if command == "check"
        else ["e2e", "B" * 42 + "A", "mb-p-demo"]
    )
    record = subprocess.check_output([*cli, "--seed", "demo", *args, "1"]).splitlines()[-1]
    note = tmp_path / "note.txt"
    note.write_bytes("name: José ".encode() + record)

    env = {**os.environ, "PYTHONIOENCODING": "ascii:strict"}
    read = [*cli, command, root]
    expected = subprocess.check_output([*read, str(note)], env=env)
    piped = subprocess.run(read, input=note.read_bytes(), capture_output=True, env=env)
    assert piped.returncode == 0, piped.stderr
    assert piped.stdout == expected
