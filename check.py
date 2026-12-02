"""Exercise the bundled input and edge cases."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def invoke(*arguments, success=True):
    result = subprocess.run(
        [sys.executable, "app.py", *arguments],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30,
    )
    if success:
        assert result.returncode == 0, result.stderr
        return json.loads(result.stdout)
    assert result.returncode == 2 and "error" in result.stderr.lower(), result


def rejects(payload, filename):
    with TemporaryDirectory() as directory:
        path = Path(directory) / filename
        path.write_text(payload, encoding="utf-8")
        invoke(str(path), "--json", success=False)

base = invoke("sample.txt", "--json")
assert base["supported_cells"] == 37 and base["supported_components"] == 1
assert base["proposed_bridge_cells"] == 3
assert sorted(row["cells"] for row in base["islands"]) == [1, 1, 1, 1, 3]
bridged = invoke("sample.txt", "--include-bridges", "--json")
assert len(bridged["islands"]) == 4 and bridged["supported_cells"] == 43
merged = invoke("sample.txt", "--include-bridges", "--adjacency", "8", "--json")
assert merged["islands"] == [{"first_row": 4, "first_column": 8, "cells": 4}]
from app import analyze

assert analyze("#")["supported_cells"] == 1 and analyze(".")["islands"] == []
rejects("##\n#\n", "bad.txt")
rejects("##\n#X\n", "bad.txt")

print("Sample and edge cases passed.")
