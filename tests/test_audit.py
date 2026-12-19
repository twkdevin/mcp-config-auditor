import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_audit(example):
    return subprocess.run(
        [sys.executable, str(ROOT / "audit.py"), str(ROOT / "examples" / example)],
        text=True,
        capture_output=True,
        check=False,
    )


def test_bad_config_reports_risks():
    result = run_audit("bad-config.json")
    assert result.returncode == 1
    assert "SHELL_WRAPPER" in result.stdout
    assert "AUTO_APPROVE" in result.stdout
    assert "PLAINTEXT_SECRET" in result.stdout
    assert "UNPINNED_NPX" in result.stdout


def test_good_config_passes():
    result = run_audit("good-config.json")
    assert result.returncode == 0
    assert result.stdout.startswith("OK:")


def test_examples_are_valid_json():
    for name in ("bad-config.json", "good-config.json"):
        json.loads((ROOT / "examples" / name).read_text())
