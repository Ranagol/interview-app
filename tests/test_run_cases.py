"""Tests for evaluation/run_cases.py, with a fake AI and fake prices (no real calls)."""

import importlib.util
import json
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

import pytest

from interview_app.shared.models_be import LLMResponse, ModelPricing, QuestionSet

# evaluation/ is a folder of scripts, not a package, so the script is loaded from its path
SCRIPT = Path(__file__).parent.parent / "evaluation" / "run_cases.py"
spec = importlib.util.spec_from_file_location("run_cases", SCRIPT)
assert spec and spec.loader
run_cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_cases)

FAKE_PRICING = ModelPricing(prompt=Decimal("0.0000001"), completion=Decimal("0.0000005"))
FAKE_LLM_RESPONSE = LLMResponse(
    question_set=QuestionSet(questions=["Q1?", "Q2?", "Q3?", "Q4?", "Q5?"]),
    model="test-model",
    input_tokens=400,
    output_tokens=200,
    response_time=1.5,
)


# The fake AI answers PHP, but fails for Ruby like a badly formatted answer would
def fake_send_request_to_llm(language, difficulty, system_prompt):
    if language == "Ruby":
        raise RuntimeError("The AI's answer did not have the expected format.")
    return FAKE_LLM_RESPONSE


def test_run_cases_saves_results_and_records_failures(tmp_path, monkeypatch):
    monkeypatch.setenv("OPENROUTER_MODEL", "test-model")
    (tmp_path / "02-prompts-for-testing").mkdir()
    (tmp_path / "02-prompts-for-testing" / "prompt_v1.txt").write_text("Write 5 questions.")
    cases = [
        {"id": "php-easy", "language": "PHP", "difficulty": "Easy"},
        {"id": "ruby-hard", "language": "Ruby", "difficulty": "Hard"},
    ]
    (tmp_path / "01-dataset").mkdir()
    (tmp_path / "01-dataset" / "dataset.json").write_text(json.dumps(cases))

    with (
        patch.object(run_cases, "send_request_to_llm", side_effect=fake_send_request_to_llm),
        patch.object(run_cases, "fetch_model_pricing", return_value=FAKE_PRICING),
    ):
        result_file = run_cases.run_cases("prompt_v1", tmp_path)

    php, ruby = json.loads(result_file.read_text())
    assert result_file == tmp_path / "03-test-results" / "result_prompt_v1.json"

    assert php["succeeded"] is True
    assert php["prompt_version"] == "prompt_v1"
    assert php["questions"] == ["Q1?", "Q2?", "Q3?", "Q4?", "Q5?"]
    assert php["cost"] == "0.0001400"  # 400 * 0.0000001 + 200 * 0.0000005

    # The failed case is saved with its error, and the run did not stop
    assert ruby["succeeded"] is False
    assert "expected format" in ruby["error"]
    assert ruby["questions"] is None

    # A second run of the same version must not overwrite the saved results
    with pytest.raises(SystemExit):
        run_cases.run_cases("prompt_v1", tmp_path)
