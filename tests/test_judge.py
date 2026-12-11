"""Tests for evaluation/judge.py, with a fake judge model (no real calls)."""

import importlib.util
import json
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

# evaluation/ is a folder of scripts, not a package, so the script is loaded from its path
SCRIPT = Path(__file__).parent.parent / "evaluation" / "judge.py"
spec = importlib.util.spec_from_file_location("judge", SCRIPT)
assert spec and spec.loader
judge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(judge)

GOOD = judge.CriterionScore(reason="All 5 questions are fine.", score=5)
FAKE_JUDGE_RESPONSE = judge.JudgeResponse(
    language_match=judge.CriterionScore(reason="Q3 is a generic HTTP question.", score=4),
    difficulty_match=GOOD,
    no_duplicates=GOOD,
    interview_usefulness=GOOD,
)


# The fake client answers every request with FAKE_JUDGE_RESPONSE
def fake_client() -> MagicMock:
    client = MagicMock()
    client.chat.completions.parse.return_value.choices[0].message.parsed = FAKE_JUDGE_RESPONSE
    return client


def test_judge_scores_results_and_skips_failed_requests(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENROUTER_JUDGE_MODEL", "judge-model")
    (tmp_path / "00-criteria").mkdir()
    (tmp_path / "00-criteria" / "criteria.md").write_text("THE CRITERIA")
    (tmp_path / "04-judge-prompt").mkdir()
    (tmp_path / "04-judge-prompt" / "judge_prompt_v1.txt").write_text("Score this.\n{criteria}")
    (tmp_path / "03-test-results").mkdir()
    results = [
        {"id": "php-easy", "language": "PHP", "difficulty": "Easy", "prompt_version": "prompt_v1",
         "succeeded": True, "questions": ["A?", "B?", "C?", "D?", "E?"]},
        {"id": "php-hard", "language": "PHP", "difficulty": "Hard", "prompt_version": "prompt_v1",
         "succeeded": False, "questions": None},
    ]
    (tmp_path / "03-test-results" / "result_prompt_v1.json").write_text(json.dumps(results))
    client = fake_client()

    with patch.object(judge, "create_client", return_value=client):
        score_file = judge.judge("prompt_v1", "judge_prompt_v1", tmp_path)

    easy, hard = json.loads(score_file.read_text())
    assert score_file == tmp_path / "05-judge-results" / "score_prompt_v1_judge_prompt_v1.json"

    assert easy["judged"] is True
    assert easy["judge_prompt_version"] == "judge_prompt_v1"
    assert easy["judge_model"] == "judge-model"
    assert easy["scores"]["language_match"] == {"reason": "Q3 is a generic HTTP question.", "score": 4}

    # The criteria are pasted into the system prompt, and the questions are numbered
    system, user = client.chat.completions.parse.call_args.kwargs["messages"]
    assert system["content"] == "Score this.\nTHE CRITERIA"
    assert "Language: PHP" in user["content"]
    assert "Q1: A?" in user["content"] and "Q5: E?" in user["content"]

    # The failed request is not sent to the judge, only the successful one is
    assert hard["judged"] is False
    assert hard["scores"] is None
    assert client.chat.completions.parse.call_count == 1

    # A second run must not overwrite the saved scores
    with pytest.raises(SystemExit):
        judge.judge("prompt_v1", "judge_prompt_v1", tmp_path)


def test_judge_error_is_saved_instead_of_stopping_the_run():
    client = MagicMock()
    client.chat.completions.parse.return_value.choices[0].message.parsed = None
    result = {"id": "php-easy", "language": "PHP", "difficulty": "Easy", "prompt_version": "prompt_v1",
              "succeeded": True, "questions": ["A?", "B?", "C?", "D?", "E?"]}

    case_score = judge.judge_case(client, "judge-model", "Score this.", result, "judge_prompt_v1")

    assert case_score["judged"] is False
    assert "empty answer" in case_score["error"]
    assert case_score["scores"] is None
