import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def test_report_scope_has_no_quota():
    prompt = (ROOT / "prompts/daily-paper-tracker.md").read_text()
    assert "Include every eligible paper" in prompt
    assert not re.search(r"\b5\s*[-–—]\s*15\b|\b(?:target|at most|limit to|up to|top)\s+\d+\s+(?:fresh\s+)?papers\b", prompt, re.I)


def test_preview_limit_does_not_truncate_scored_candidates(tmp_path):
    papers = [
        {"doi": f"10.1234/{i}", "title": f"Study {i} of hippocampal episodic memory", "abstract": "Memory retrieval and temporal context"}
        for i in range(75)
    ]
    candidates = tmp_path / "candidates.json"
    seen = tmp_path / "seen.json"
    scored = tmp_path / "scored.json"
    candidates.write_text(json.dumps(papers))
    seen.write_text(json.dumps({papers[0]["doi"]: "2026-12-01"}))
    result = subprocess.run(
        [sys.executable, ROOT / "scripts/score.py", candidates, seen, scored, "3"],
        capture_output=True, text=True, check=True,
    )
    assert len(re.findall("^T: ", result.stdout, re.M)) == 3
    assert {p["doi"] for p in json.loads(scored.read_text())} == {p["doi"] for p in papers[1:]}
