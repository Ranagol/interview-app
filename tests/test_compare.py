"""Tests for evaluation/compare.py, with small fake result and score files."""

import importlib.util
import json
from pathlib import Path

import pytest

# evaluation/ is a folder of scripts, not a package, so the script is loaded from its path
SCRIPT = Path(__file__).parent.parent / "evaluation" / "compare.py"
spec = importlib.util.spec_from_file_location("compare", SCRIPT)
assert spec and spec.loader
compare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(compare)


# One case of a score file. scores = the 4 criterion scores: language, difficulty, duplicates, usefulness
def score(case_id: str, language: str, scores: tuple[int, int, int, int]) -> dict:
    criteria = ["language_match", "difficulty_match", "no_duplicates", "interview_usefulness"]
    return {
        "id": case_id,
        "language": language,
        "difficulty": "Easy",
        "judged": True,
        "scores": {criterion: {"reason": "-", "score": value} for criterion, value in zip(criteria, scores)},
    }


# Writes the result and score files of one prompt into the fake evaluation folder
def save_prompt_files(eval_dir: Path, prompt: str, succeeded: list[bool], scores: list[dict]) -> None:
    (eval_dir / "03-test-results").mkdir(exist_ok=True)
    (eval_dir / "05-judge-results").mkdir(exist_ok=True)
    results = [{"id": case["id"], "succeeded": ok} for case, ok in zip(scores, succeeded)]
    (eval_dir / "03-test-results" / f"result_{prompt}.json").write_text(json.dumps(results))
    (eval_dir / "05-judge-results" / f"score_{prompt}_judge_prompt_v1.json").write_text(json.dumps(scores))


def test_compare_shows_changes_and_says_not_better_when_an_average_drops(tmp_path):
    save_prompt_files(tmp_path, "prompt_v1", [True, True], [
        score("php-easy", "PHP", (5, 5, 5, 3)),
        score("ruby-easy", "Ruby", (5, 5, 5, 3)),
    ])
    save_prompt_files(tmp_path, "prompt_v2", [True, True], [
        score("php-easy", "PHP", (4, 5, 5, 5)),
        score("ruby-easy", "Ruby", (5, 5, 5, 5)),
    ])

    comparison_file = compare.compare("prompt_v1", "prompt_v2", "judge_prompt_v1", tmp_path)
    comparison = comparison_file.read_text()

    assert comparison_file == tmp_path / "07-comparison-results" / "comparison_prompt_v1_prompt_v2_judge_prompt_v1.txt"
    assert "5 → 4 ▼" in comparison  # php-easy, Language
    assert "3 → 5 ▲" in comparison  # php-easy, Usefulness
    assert "5.00 → 4.50 ▼" in comparison  # Language average over both cases
    assert "Requests succeeded: 2/2 → 2/2" in comparison

    # Usefulness went up, but Language dropped, so the rule says not better
    assert "Verdict: NOT BETTER" in comparison
    assert "- Language average dropped: 5.00 → 4.50" in comparison

    # A second run must not overwrite the saved comparison
    with pytest.raises(SystemExit):
        compare.compare("prompt_v1", "prompt_v2", "judge_prompt_v1", tmp_path)


def test_compare_says_better_when_nothing_drops_and_one_average_goes_up(tmp_path):
    save_prompt_files(tmp_path, "prompt_v1", [True], [score("php-easy", "PHP", (5, 5, 5, 3))])
    save_prompt_files(tmp_path, "prompt_v3", [True], [score("php-easy", "PHP", (5, 5, 5, 4))])

    comparison = compare.compare("prompt_v1", "prompt_v3", "judge_prompt_v1", tmp_path).read_text()

    assert "Verdict: BETTER" in comparison
    assert "- Usefulness average went up: 3.00 → 4.00" in comparison


def test_compare_says_not_better_when_a_request_failed(tmp_path):
    save_prompt_files(tmp_path, "prompt_v1", [True], [score("php-easy", "PHP", (5, 5, 5, 3))])
    save_prompt_files(tmp_path, "prompt_v3", [False], [score("php-easy", "PHP", (5, 5, 5, 4))])

    comparison = compare.compare("prompt_v1", "prompt_v3", "judge_prompt_v1", tmp_path).read_text()

    assert "Verdict: NOT BETTER" in comparison
    assert "- Requests that failed: 1" in comparison
